"""CLI-команда вывода текущего реестра отчетов."""

from __future__ import annotations

import typer

from report_platform.cli.printers import print_registry
from report_platform.services.report_registry import ReportRegistryService


def register(app: typer.Typer) -> None:
    """Регистрирует команду чтения и вывода реестра отчетов.

    Args:
        app: Экземпляр Typer-приложения.

    Returns:
        None.
    """
    @app.command("get-reports-list")
    def get_reports_list(ctx: typer.Context) -> None:
        """Загружает и печатает реестр отчетов.

        Args:
            ctx: Контекст Typer с объектом настроек.

        Returns:
            None.
        """
        settings = ctx.obj["settings"]
        service = ReportRegistryService(
            settings.paths.reports_dir,
            settings.paths.reports_list_file,
        )
        registry = service.load()
        print_registry(registry, settings.paths.reports_dir)
