"""Пакет командного интерфейса report_platform."""

__version__ = "0.1.0"

def main() -> None:
    """Запускает Typer-приложение командной строки."""
    from report_platform.cli.app import app

    app()


__all__ = ["main", "__version__"]
