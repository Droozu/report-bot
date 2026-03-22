from __future__ import annotations

import typer

from report_platform.cli.printers import print_registry
from report_platform.services.report_registry import ReportRegistryService


def register(app: typer.Typer) -> None:
    @app.command("delete-report-from-list")
    def delete_report_from_list(
        ctx: typer.Context,
        report_id: str = typer.Argument(..., help="Registry report ID to delete"),
    ) -> None:
        """Delete a report from the registry file only."""
        settings = ctx.obj["settings"]
        service = ReportRegistryService(
            settings.paths.reports_dir,
            settings.paths.reports_list_file,
        )
        registry = service.delete(report_id)
        print_registry(registry, settings.paths.reports_dir)
