"""Поиск и перечисление директорий отчетов в каталоге reports."""

from __future__ import annotations

from pathlib import Path


def discover_report_dirs(reports_dir: Path) -> list[Path]:
    """Возвращает список валидных директорий отчетов.

    Args:
        reports_dir: Корневая директория, где находятся отчеты.

    Returns:
        Отсортированный список директорий с файлом report.yaml.
    """
    return sorted(
        [
            path
            for path in reports_dir.iterdir()
            if path.is_dir() and (path / "report.yaml").exists()
        ]
    )
