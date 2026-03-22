"""Валидация структуры и настроек отдельного отчета на диске."""

from __future__ import annotations

from pathlib import Path

from report_platform.exceptions.validation import ReportValidationError
from report_platform.infra.reports.file_loader import (
    load_query_text,
    load_report_definition,
)
from report_platform.services.sql_guard import validate_read_only_sql
from report_platform.utils.import_strings import import_from_string


def validate_report_dir(report_dir: Path) -> None:
    """Проверяет корректность файлов и конфигурации конкретного отчета.

    Args:
        report_dir: Путь к директории отчета.

    Returns:
        None.
    """
    report = load_report_definition(report_dir)

    query_path = report_dir / report.query.file
    if not query_path.exists():
        raise ReportValidationError(f"Отсутствует файл query.sql: {query_path}")

    sql = load_query_text(report_dir, report.query.file)
    validate_read_only_sql(sql, report.query.guard)

    if report.render.local_file is not None:
        local_renderer_path = report_dir / report.render.local_file
        if local_renderer_path.exists():
            # local renderer presence is enough here
            pass

    try:
        import_from_string(report.render.package_fallback)
    except (ValueError, ImportError, AttributeError) as exc:
        raise ReportValidationError(
            f"Не удалось импортировать fallback renderer '{report.render.package_fallback}': {exc}"
        ) from exc

    try:
        report.output.filename_template.format(
            **{parameter.name: f"<{parameter.name}>" for parameter in report.parameters}
        )
    except (IndexError, KeyError, ValueError) as exc:
        raise ReportValidationError(
            f"Не верное название output.filename_template для отчета '{report.id}': {exc}"
        ) from exc
