from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import Field

from .artifact import ArtifactRef
from .base import StrictModel
from .enums import TriggerSource
from .telegram import TelegramDeliveryReceipt


class RunRequest(StrictModel):
    report_id: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    trigger: TriggerSource = TriggerSource.CLI
    dry_run: bool = False


class RunResult(StrictModel):
    report_id: str
    started_at: datetime
    finished_at: datetime
    success: bool
    row_count: int = Field(default=0, ge=0)
    artifact: ArtifactRef | None = None
    deliveries: list[TelegramDeliveryReceipt] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    error: str | None = None
