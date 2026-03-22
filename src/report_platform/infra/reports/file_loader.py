from __future__ import annotations

from pathlib import Path

from report_platform.config.loader import load_yaml_file
from report_platform.models.report import ReportDefinition


def load_report_definition(report_dir: Path) -> ReportDefinition:
    raw = load_yaml_file(report_dir / "report.yaml")
    return ReportDefinition.model_validate(raw)


def load_query_text(report_dir: Path, filename: str | Path) -> str:
    path = report_dir / filename
    return path.read_text(encoding="utf-8")
