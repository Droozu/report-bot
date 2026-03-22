"""Пакет командного интерфейса report_platform."""
from report_platform.cli.app import app

__version__ = "0.1.0"

def main() -> None:
    """Запускает Typer-приложение командной строки."""

    app()


__all__ = ["main", "__version__"]
