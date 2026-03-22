"""CLI-команда синхронизации реестра отчетов с файловой системой."""

from __future__ import annotations

import typer

from report_platform.cli.printers import print_registry
from report_platform.services.report_registry import ReportRegistryService


def register(app: typer.Typer) -> None:
    """Регистрирует команду обновления файла реестра отчетов.

    Args:
        app: Экземпляр Typer-приложения.

    Returns:
        None.
    """
    @app.command("update-reports-list")
    def update_reports_list(ctx: typer.Context) -> None:
        """Обнаруживает папки отчетов и обновляет файл state/reports_list.yaml.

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
        registry = service.sync_with_reports_dir()
        print_registry(registry, settings.paths.reports_dir)
