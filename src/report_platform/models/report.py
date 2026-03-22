from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import Field, model_validator

from .base import StrictModel
from .enums import OutputFormat, ParameterType


class ReportParameter(StrictModel):
    name: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    type: ParameterType = ParameterType.STRING
    required: bool = True
    default: Any = None
    description: str | None = None
    choices: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_choice_parameter(self) -> "ReportParameter":
        if self.type == ParameterType.CHOICE and not self.choices:
            raise ValueError(f"parameter '{self.name}' of type 'choice' must define choices")
        if self.type != ParameterType.CHOICE and self.choices:
            raise ValueError(f"parameter '{self.name}' has choices but is not 'choice'")
        return self


class QueryGuardPolicy(StrictModel):
    enabled: bool = True
    allow_with: bool = True
    deny_keywords: list[str] = Field(default_factory=list)


class QuerySpec(StrictModel):
    file: Path = Path("query.sql")
    placeholders_order: list[str] = Field(default_factory=list)
    fetch_size: int = Field(default=10_000, ge=1)
    timeout_seconds: int | None = Field(default=None, ge=1)
    guard: QueryGuardPolicy = Field(default_factory=QueryGuardPolicy)


class RenderSpec(StrictModel):
    local_file: Path | None = Path("render.py")
    callable: str = "render"
    package_fallback: str
    options: dict[str, Any] = Field(default_factory=dict)


class CsvOptions(StrictModel):
    delimiter: str = ";"
    encoding: str = "utf-8-sig"
    include_index: bool = False


class XlsxOptions(StrictModel):
    sheet_name: str = "Report"
    freeze_panes: str | None = "A2"
    auto_filter: bool = True
    auto_width: bool = True


class OutputSpec(StrictModel):
    format: OutputFormat = OutputFormat.XLSX
    filename_template: str
    csv: CsvOptions = Field(default_factory=CsvOptions)
    xlsx: XlsxOptions = Field(default_factory=XlsxOptions)


class TelegramDeliverySpec(StrictModel):
    enabled: bool = True
    chat_ids: list[int] = Field(default_factory=list)
    caption_template: str | None = None
    send_as_document: bool = True
    disable_notification: bool = False


class DeliverySpec(StrictModel):
    telegram: TelegramDeliverySpec = Field(default_factory=TelegramDeliverySpec)


class NotificationSpec(StrictModel):
    notify_admin_on_failure: bool = True
    notify_admin_on_success: bool = False


class ScheduleSpec(StrictModel):
    cron: str | None = None
    timezone: str = "Europe/Tallinn"


class RuntimeSpec(StrictModel):
    fail_on_empty: bool = False
    cleanup_local_artifact: bool = False
    max_rows: int | None = Field(default=None, ge=1)


class ReportDefinition(StrictModel):
    api_version: int = 1
    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    name: str
    enabled: bool = True
    description: str | None = None
    tags: list[str] = Field(default_factory=list)
    source: str

    parameters: list[ReportParameter] = Field(default_factory=list)
    query: QuerySpec
    render: RenderSpec
    output: OutputSpec
    delivery: DeliverySpec = Field(default_factory=DeliverySpec)
    notifications: NotificationSpec = Field(default_factory=NotificationSpec)
    schedule: ScheduleSpec | None = None
    runtime: RuntimeSpec = Field(default_factory=RuntimeSpec)

    @model_validator(mode="after")
    def validate_parameter_mapping(self) -> "ReportDefinition":
        parameter_names = [item.name for item in self.parameters]
        if len(parameter_names) != len(set(parameter_names)):
            raise ValueError("parameter names must be unique")
        parameter_set = set(parameter_names)
        for placeholder in self.query.placeholders_order:
            if placeholder not in parameter_set:
                raise ValueError(
                    f"query placeholder '{placeholder}' is not defined in parameters"
                )
        return self
