"""Загрузка YAML-конфигурации и подстановка переменных окружения."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

from report_platform.exceptions.config import ConfigError


def _expand_env(value: Any) -> Any:
    """
    Рекурсивно подставляет переменные окружения в строках структуры данных.
    Args:
        value: Произвольное значение из YAML (строка, список, словарь или скаляр).
    Returns:
        Значение той же структуры с подставленными переменными окружения.
    """
    if isinstance(value, str):
        return os.path.expandvars(value)
    if isinstance(value, list):
        return [_expand_env(item) for item in value]
    if isinstance(value, dict):
        return {key: _expand_env(item) for key, item in value.items()}
    return value


def load_yaml_file(path: Path) -> dict[str, Any]:
    """Читает YAML-файл конфигурации и возвращает его как словарь.
    Args:
        path: Путь к YAML-файлу конфигурации.
    Returns:
        Словарь с данными конфигурации после подстановки переменных окружения.
    """
    if not path.exists():
        raise ConfigError(f"Конфигурационный файл не найден: {path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise ConfigError(f"Не удалось разобрать YAML конфигурацию {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"Конфигурационный файл должен содержать отображение в корне: {path}")
    return _expand_env(data)
