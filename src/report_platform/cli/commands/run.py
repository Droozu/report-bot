"""CLI-команда запуска отчета с параметрами и флагом dry-run."""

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
    """Преобразует повторяемые аргументы --param в словарь ключ-значение.

    Args:
        items: Список строк формата key=value или None.

    Returns:
        Словарь параметров для запуска отчета.
    """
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
    """Регистрирует команду запуска отчета в CLI-приложении.

    Args:
        app: Экземпляр Typer-приложения.

    Returns:
        None.
    """
    @app.command("run")
    def run(
        ctx: typer.Context,
        report_id: str = typer.Argument(..., help="Report ID / folder name"),
        param: ParamList = None,
        dry_run: bool = typer.Option(False, help="Generate artifact but skip Telegram delivery"),
    ) -> None:
        """Запускает отчет по его идентификатору.

        Args:
            ctx: Контекст Typer с объектом настроек.
            report_id: Идентификатор отчета (имя папки отчета).
            param: Повторяемые параметры вида key=value.
            dry_run: Если True, выполняет без доставки результата.

        Returns:
            None.
        """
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
