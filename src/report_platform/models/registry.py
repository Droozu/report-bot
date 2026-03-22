"""Модели реестра отчетов, доступных в системе."""
from __future__ import annotations

from datetime import datetime

from pydantic import Field

from .base import StrictModel


class ReportRegistryItem(StrictModel):
    """
        Элемент реестра одного отчета.

    Args:
        report_id: Идентификатор отчета.
        enabled: Признак доступности отчета.
        visible_in_cli: Отображать ли отчет в CLI.
        visible_in_telegram: Отображать ли отчет в Telegram.
        visible_in_matrix: Отображать ли отчет в Matrix.
        added_at: Время добавления в реестр.
        updated_at: Время последнего обновления.
        notes: Дополнительные заметки.

    Returns:
        Экземпляр записи реестра отчета.
    """
    report_id: str
    enabled: bool = True
    visible_in_cli: bool = True
    visible_in_telegram: bool = False
    visible_in_matrix: bool = False
    added_at: datetime | None = None
    updated_at: datetime | None = None
    notes: str | None = None


class ReportsRegistry(StrictModel):
    """
        Коллекция записей реестра отчетов.

    Args:
        reports: Список записей реестра.

    Returns:
        Экземпляр реестра отчетов.
    """
    reports: list[ReportRegistryItem] = Field(default_factory=list)
