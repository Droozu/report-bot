"""Основной Typer-приложение и регистрация CLI-команд."""

from __future__ import annotations

import typer

from report_platform.cli.commands.delete_report_from_list import (
    register as register_delete,
)
from report_platform.cli.commands.get_reports_list import register as register_get
from report_platform.cli.commands.run import register as register_run
from report_platform.cli.commands.update_reports_list import register as register_update
from report_platform.cli.commands.validate import register as register_validate
from report_platform.config.logging import configure_logging
from report_platform.config.settings import AppSettings, get_settings

app = typer.Typer(help="RedDataBase -> artifact -> Matrix or Telegram reporting pipeline")


@app.callback()
def callback(
    ctx: typer.Context,
    config: str = typer.Option(
        "config/app.yaml",
        "--config",
        help="Путь к файлу конфигурации YAML приложения",
    ),
) -> None:
    """Инициализирует настройки и логирование перед выполнением любой команды.
    Args:
        ctx: Контекст Typer-приложения.
        config: Путь к YAML-файлу конфигурации.
    Returns:
        None.
    """
    if ctx.resilient_parsing:
        return
    settings: AppSettings = get_settings(config)
    configure_logging(settings)
    ctx.obj = {"settings": settings}

register_get(app)
register_update(app)
register_delete(app)
register_validate(app)
register_run(app)

if __name__ == "__main__":
    app()
