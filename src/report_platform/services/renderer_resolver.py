"""Выбор функции рендеринга: локальный файл или fallback из пакета."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

import pandas as pd

from report_platform.infra.reports.local_renderer_loader import load_local_renderer
from report_platform.models.report import ReportDefinition
from report_platform.utils.import_strings import import_from_string

RendererCallable = Callable[[pd.DataFrame], pd.DataFrame]


def resolve_renderer(report_dir: Path, report: ReportDefinition):
    """Определяет функцию рендеринга для конкретного отчета.

    Args:
        report_dir: Директория отчета на диске.
        report: Определение отчета с настройками render.

    Returns:
        Вызываемая функция рендеринга DataFrame.
    """
    if report.render.local_file is not None:
        local_path = report_dir / report.render.local_file
        if local_path.exists():
            return load_local_renderer(local_path, report.render.callable)
    return import_from_string(report.render.package_fallback)
