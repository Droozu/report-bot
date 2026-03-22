"""CLI-команда проверки конфигурации и отчетов."""

from __future__ import annotations

import typer
from rich.console import Console

from report_platform.exceptions.validation import ReportValidationError
from report_platform.services.report_catalog import discover_report_dirs
from report_platform.services.report_validator import validate_report_dir

console = Console()


def register(app: typer.Typer) -> None:
    """Регистрирует команду проверки отчетов в приложении CLI.

    Args:
        app: Экземпляр Typer-приложения.

    Returns:
        None.
    """
    @app.command("validate")
    def validate(ctx: typer.Context) -> None:
        """Проверяет валидность конфигурации и всех найденных отчетов.

        Args:
            ctx: Контекст Typer с объектом настроек.

        Returns:
            None.
        """
        settings = ctx.obj["settings"]
        report_dirs = discover_report_dirs(settings.paths.reports_dir)
        if not report_dirs:
            console.print("[yellow]Не найдено отчетов.[/yellow]")
            raise typer.Exit(code=0)

        failed = False
        for report_dir in report_dirs:
            try:
                validate_report_dir(report_dir)
                console.print(f"[green]OK[/green] {report_dir.name}")
            except ReportValidationError as exc:
                failed = True
                console.print(f"[red]FAIL[/red] {report_dir.name}: {exc}")
        if failed:
            raise typer.Exit(code=1)
