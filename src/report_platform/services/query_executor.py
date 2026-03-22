"""Выполнение SQL-запросов отчетов и получение результата в DataFrame."""

from __future__ import annotations

import pandas as pd

from report_platform.infra.db.firebird_client import FirebirdClient
from report_platform.models.report import ReportDefinition
from report_platform.models.settings import FirebirdSourceSettings
from report_platform.utils.placeholders import build_positional_params


class QueryExecutor:
    """Сервис выполнения SQL-запросов в источнике данных Firebird.

    Args:
        db_source: Настройки источника базы данных.

    Returns:
        Экземпляр исполнителя SQL-запросов.
    """

    def __init__(self, db_source: FirebirdSourceSettings) -> None:
        """Создает клиент БД для последующих запросов отчета.

        Args:
            db_source: Настройки подключения к базе данных.

        Returns:
            None.
        """
        self.client = FirebirdClient(db_source)

    def run(
        self,
        report: ReportDefinition,
        sql: str,
        parameters: dict[str, object],
    ) -> pd.DataFrame:
        """Выполняет SQL-запрос отчета с позиционными параметрами.

        Args:
            report: Определение отчета.
            sql: Текст SQL-запроса.
            parameters: Словарь входных параметров отчета.

        Returns:
            DataFrame с результатом выполнения запроса.
        """
        positional_params = build_positional_params(report, parameters)
        return self.client.execute_query_to_dataframe(
            sql,
            positional_params,
            timeout_seconds=report.query.timeout_seconds,
            fetch_size=report.query.fetch_size,
        )
