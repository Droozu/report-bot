from __future__ import annotations

from typing import Annotated

import typer

from report_platform.cli.printers import print_run_result
from report_platform.models.execution import RunRequest
from report_platform.services.report_runner import ReportRunner

ParamList = Annotated[
    list[str] | None,
    typer.Option(
        "--param",
        help="Repeatable key=value parameter. Example: --param start_date=2026-03-01",
    ),
]


def _parse_params(items: list[str] | None) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in items or []:
        if "=" not in item:
            raise typer.BadParameter(
                f"Invalid parameter '{item}'. Expected key=value syntax."
            )
        key, value = item.split("=", maxsplit=1)
        result[key] = value
    return result


def register(app: typer.Typer) -> None:
    @app.command("run")
    def run(
        ctx: typer.Context,
        report_id: str = typer.Argument(..., help="Report ID / folder name"),
        param: ParamList = None,
        dry_run: bool = typer.Option(False, help="Generate artifact but skip Telegram delivery"),
    ) -> None:
        """Run a report by ID."""
        settings = ctx.obj["settings"]
        request = RunRequest(
            report_id=report_id,
            parameters=_parse_params(param),
            dry_run=dry_run,
        )
        result = ReportRunner(settings).run(request)
        print_run_result(result)
        if not result.success:
            raise typer.Exit(code=1)
