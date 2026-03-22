"""CLI-команда удаления отчета из файла реестра."""

from __future__ import annotations

import typer

from report_platform.cli.printers import print_registry
from report_platform.services.report_registry import ReportRegistryService


def register(app: typer.Typer) -> None:
    """Регистрирует команду удаления записи отчета из реестра.

    Args:
        app: Экземпляр Typer-приложения.

    Returns:
        None.
    """

    @app.command("delete-report-from-list")
    def delete_report_from_list(
        ctx: typer.Context,
        report_id: str = typer.Argument(..., help="Registry report ID to delete"),
    ) -> None:
        """Удаляет отчет из файла реестра без удаления его папки на диске.

        Args:
            ctx: Контекст Typer с объектом настроек.
            report_id: Идентификатор отчета в реестре.

        Returns:
            None.
        """
        if not isinstance(ctx.obj, dict) or "settings" not in ctx.obj:
            raise typer.BadParameter("В объекте Settings отсутствует объект настроек из контекста Typer.")
        settings = ctx.obj["settings"]
        service = ReportRegistryService(
            settings.paths.reports_dir,
            settings.paths.reports_list_file,
        )
        try:
            registry = service.delete(report_id)
        except KeyError as exc:
            typer.echo(f"Отчет с идентификатором '{report_id}' не найден в реестре.")
            raise typer.Exit(code=1) from exc
        print_registry(registry, settings.paths.reports_dir)
