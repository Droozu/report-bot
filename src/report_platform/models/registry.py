from __future__ import annotations

from datetime import datetime

from pydantic import Field

from .base import StrictModel


class ReportRegistryItem(StrictModel):
    report_id: str
    enabled: bool = True
    visible_in_cli: bool = True
    visible_in_telegram: bool = True
    added_at: datetime | None = None
    updated_at: datetime | None = None
    notes: str | None = None


class ReportsRegistry(StrictModel):
    reports: list[ReportRegistryItem] = Field(default_factory=list)
