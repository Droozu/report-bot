"""Настройка системного логирования приложения на основе конфигурации."""

from __future__ import annotations

import logging
from pathlib import Path

from report_platform.config.settings import AppSettings


def configure_logging(settings: AppSettings) -> None:
    """Применяет настройки логирования для консоли и файла.

    Args:
        settings: Экземпляр настроек приложения с секцией logging.

    Returns:
        None.
    """
    level = getattr(logging, settings.logging.level, logging.INFO)
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if settings.logging.file_enabled:
        log_path = Path(settings.logging.file_path)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_path, encoding="utf-8"))

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
        force=True,
    )
