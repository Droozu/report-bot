"""Оркестрация полного цикла выполнения отчета от SQL до доставки."""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from report_platform.config.loader import load_yaml_file
from report_platform.config.settings import AppSettings
from report_platform.exceptions.execution import ExecutionError
from report_platform.infra.reports.file_loader import (
    load_query_text,
    load_report_definition,
)
from report_platform.models.execution import RunRequest, RunResult
from report_platform.models.matrix import MatrixDeliveryReceipt
from report_platform.models.telegram import TelegramDeliveryReceipt
from report_platform.services.artifact_builder import ArtifactBuilder
from report_platform.services.matrix_delivery import MatrixDeliveryService
from report_platform.services.query_executor import QueryExecutor
from report_platform.services.renderer_resolver import resolve_renderer
from report_platform.services.sql_guard import validate_read_only_sql
from report_platform.services.telegram_delivery import TelegramDeliveryService
from report_platform.utils.get_worked_timer import get_worked_timer
from report_platform.utils.placeholders import resolve_parameters

logger = logging.getLogger(__name__)


class ReportRunner:
    """Запускает отчеты и объединяет все этапы пайплайна в один процесс.

    Args:
        settings: Глобальные настройки приложения.

    Returns:
        Экземпляр сервиса запуска отчета.
    """

    def __init__(self, settings: AppSettings) -> None:
        """Сохраняет настройки для последующего выполнения отчетов.
        Args:
            settings: Глобальные настройки приложения.
        Returns:
            None.
        """
        self.settings = settings

    def _load_report_dir(self, report_id: str) -> Path:
        """Проверяет существование директории отчета и возвращает ее путь.

        Args:
            report_id: Идентификатор отчета.

        Returns:
            Путь к директории отчета.
        """
        report_dir = self.settings.paths.reports_dir / report_id
        if not report_dir.exists():
            raise ExecutionError(f"Директория отчета не найдена: {report_dir}")
        return report_dir

    @get_worked_timer
    def run(self, request: RunRequest) -> RunResult:
        """Выполняет отчет и возвращает структурированный результат запуска.
        Args:
            request: Запрос на запуск отчета с параметрами.
        Returns:
            Итог выполнения отчета, включая ошибки и артефакт.
        """
        started_at = datetime.now(timezone.utc)
        report_dir = self._load_report_dir(request.report_id)
        report = load_report_definition(report_dir)
        a = load_yaml_file(report_dir / "report.yaml")
        sql = load_query_text(report_dir, report.query.file)
        validate_read_only_sql(sql, report.query.guard)

        parameters = resolve_parameters(report, request.parameters)
        db_source = self.settings.get_db_source(report.source)
        executor = QueryExecutor(db_source)
        renderer = resolve_renderer(report_dir, report)

        try:
            query_started_at = time.perf_counter()
            dataframe = executor.run(report, sql, parameters)
            query_time_seconds = time.perf_counter() - query_started_at
            if report.runtime.max_rows is not None and len(
                dataframe.index
            ) > report.runtime.max_rows:
                raise ExecutionError(
                    f"Отчет вернул {len(dataframe.index)} строк, превышая runtime.max_rows"
                )
            if dataframe.empty and report.runtime.fail_on_empty:
                raise ExecutionError("Отчет не вернул строк и fail_on_empty=true")

            rendered_df: pd.DataFrame | Path = renderer(
                dataframe,
                options=report.render.options,
                context={
                    "report_id": report.id,
                    "parameters": parameters,
                },
            )

            if report.render.isDefault and isinstance(rendered_df, pd.DataFrame):
                artifact = ArtifactBuilder(self.settings.paths.artifacts_dir).build(
                    report,
                    rendered_df,
                    parameters,
                )
            if not report.render.isDefault and isinstance(rendered_df, Path):
                artifact = ArtifactBuilder(self.settings.paths.artifacts_dir).file_preparation(
                    report=report,
                    file_path=rendered_df,
                    parameters=parameters,
                    row_count=len(dataframe.index),
                )

            deliveries: list[TelegramDeliveryReceipt | MatrixDeliveryReceipt] = []
            if not request.dry_run:
                execution_time_seconds = (datetime.now(timezone.utc) -
                                          started_at).total_seconds()
                extra_context: dict[str, object] = {
                    "execution_time_seconds": execution_time_seconds,
                    "query_time_seconds": query_time_seconds,
                }
                if report.delivery.telegram.enabled:
                    deliveries.extend(
                        TelegramDeliveryService(self.settings.telegram).deliver(
                            report,
                            artifact,
                            parameters,
                            extra_context=extra_context,
                        )
                    )
                if report.delivery.matrix.enabled:
                    deliveries.extend(
                        MatrixDeliveryService(self.settings.matrix).deliver(
                            report,
                            artifact,
                            parameters,
                            extra_context=extra_context,
                        )
                    )

            return RunResult(
                report_id=report.id,
                started_at=started_at,
                finished_at=datetime.now(timezone.utc),
                success=True,
                row_count=len(rendered_df.index),
                artifact=artifact,
                deliveries=deliveries,
            )
        except Exception as exc:
            logger.exception(
                "Отчет execution не выполнен для report_id=%s", request.report_id
            )
            return RunResult(
                report_id=request.report_id,
                started_at=started_at,
                finished_at=datetime.now(timezone.utc),
                success=False,
                error=str(exc),
            )
