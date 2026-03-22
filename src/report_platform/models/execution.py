"""Модели запроса и результата выполнения отчета"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import Field

from .artifact import ArtifactRef
from .base import StrictModel
from .enums import TriggerSource
from .matrix import MatrixDeliveryReceipt
from .telegram import TelegramDeliveryReceipt


class RunRequest(StrictModel):
    """
        Входные параметры запуска отчета.

    Args:
        report_id: Идентификатор отчета.
        parameters: Параметры выполнения отчета.
        trigger: Источник запуска.
        dry_run: Выполнять без доставки результата.

    Returns:
        Экземпляр запроса на выполнение отчета.
    """
    report_id: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    trigger: TriggerSource = TriggerSource.CLI
    dry_run: bool = False


class RunResult(StrictModel):
    """
        Итог выполнения отчета.

    Args:
        report_id: Идентификатор отчета.
        started_at: Время начала выполнения.
        finished_at: Время завершения выполнения.
        success: Флаг успешности выполнения.
        row_count: Количество строк в результате.
        artifact: Ссылка на сформированный артефакт.
        deliveries: Результаты доставки.
        warnings: Предупреждения в процессе выполнения.
        error: Текст ошибки при неуспехе.

    Returns:
        Экземпляр результата выполнения отчета.
    """
    report_id: str
    started_at: datetime
    finished_at: datetime
    success: bool
    row_count: int = Field(default=0, ge=0)
    artifact: ArtifactRef | None = None
    deliveries: list[TelegramDeliveryReceipt | MatrixDeliveryReceipt] = Field(
        default_factory=list
    )
    warnings: list[str] = Field(default_factory=list)
    error: str | None = None
