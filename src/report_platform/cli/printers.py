from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.table import Table

from report_platform.models.execution import RunResult
from report_platform.models.registry import ReportsRegistry

console = Console()


def print_registry(registry: ReportsRegistry, reports_dir: Path) -> None:
    """Отображает отформатированную таблицу отчетов из ReportsRegistry,
    показывая идентификатор каждого отчета, статус включения, видимость в CLI и Telegram,
    наличие на диске и примечания с использованием библиотеки rich."""
    table = Table(title="Reports registry")
    table.add_column("Report ID")
    table.add_column("Enabled")
    table.add_column("CLI")
    table.add_column("Telegram")
    table.add_column("Exists on disk")
    table.add_column("Notes")

    for item in registry.reports:
        exists = (reports_dir / item.report_id).exists()
        table.add_row(
            item.report_id,
            str(item.enabled),
            str(item.visible_in_cli),
            str(item.visible_in_telegram),
            str(exists),
            item.notes or "",
        )
    console.print(table)


def print_run_result(result: RunResult) -> None:
    if result.success:
        console.print(f"[green]Report completed:[/green] {result.report_id}")
        console.print(f"Rows: {result.row_count}")
        if result.artifact is not None:
            console.print(f"Artifact: {result.artifact.path}")
        if result.deliveries:
            console.print(f"Telegram deliveries: {len(result.deliveries)}")
    else:
        console.print(f"[red]Report failed:[/red] {result.report_id}")
        if result.error:
            console.print(result.error)
