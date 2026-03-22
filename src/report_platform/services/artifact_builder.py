"""Формирование файловых артефактов отчетов в нужном формате."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from report_platform.infra.artifacts.csv_writer import write_csv
from report_platform.infra.artifacts.xlsx_writer import write_xlsx
from report_platform.models.artifact import ArtifactRef
from report_platform.models.enums import OutputFormat
from report_platform.models.report import ReportDefinition
from report_platform.utils.placeholders import render_filename


class ArtifactBuilder:
    """Сервис сборки артефакта отчета из DataFrame.

    Args:
        artifacts_dir: Базовая директория для выходных артефактов.

    Returns:
        Экземпляр сборщика артефактов.
    """

    def __init__(self, artifacts_dir: Path) -> None:
        """Сохраняет директорию для размещения артефактов.

        Args:
            artifacts_dir: Путь к каталогу артефактов.

        Returns:
            None.
        """
        self.artifacts_dir = artifacts_dir

    def build(
        self,
        report: ReportDefinition,
        df: pd.DataFrame,
        parameters: dict[str, object],
    ) -> ArtifactRef:
        """Создает файл артефакта и возвращает его метаданные.

        Args:
            report: Определение отчета с параметрами output.
            df: Подготовленный DataFrame для выгрузки.
            parameters: Параметры запуска для шаблона имени файла.

        Returns:
            Ссылка на сформированный артефакт.
        """
        filename = render_filename(report.output.filename_template, parameters)
        path = self.artifacts_dir / report.id / filename
        if report.output.format == OutputFormat.CSV:
            write_csv(df, path, report.output.csv)
        elif report.output.format == OutputFormat.XLSX:
            write_xlsx(df, path, report.output.xlsx)
        else:  # pragma: no cover - protected by enum
            raise ValueError(f"Неизвестный формат вывода: {report.output.format}")
        return ArtifactRef(
            format=report.output.format,
            path=path,
            filename=filename,
            row_count=len(df.index),
            size_bytes=path.stat().st_size,
        )

    def file_preparation(
        self,
        report: ReportDefinition,
        file_path: Path,
        parameters: dict[str, object],
        row_count: int,
    ) -> ArtifactRef:
        """Подготавливает существующий файл как артефакт для доставки.
        Args:
            report: Определение отчета с параметрами output.
            file_path: Путь к существующему файлу.
            parameters: Параметры запуска для шаблона имени файла.
            row_count: Количество строк в файле, если известно.

        Returns:
            Ссылка на подготовленный артефакт.
        """
        filename = render_filename(report.output.filename_template, parameters)
        return ArtifactRef(
            format=report.output.format,
            path=file_path,
            filename=filename,
            row_count=row_count,
            size_bytes=file_path.stat().st_size,
        )
