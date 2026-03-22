from __future__ import annotations

import typer

from report_platform.cli.printers import print_registry
from report_platform.services.report_registry import ReportRegistryService


def register(app: typer.Typer) -> None:
    @app.command("get-reports-list")
    def get_reports_list(ctx: typer.Context) -> None:
        """Print the reports registry."""
        settings = ctx.obj["settings"]
        service = ReportRegistryService(
            settings.paths.reports_dir,
            settings.paths.reports_list_file,
        )
        registry = service.load()
        print_registry(registry, settings.paths.reports_dir)
