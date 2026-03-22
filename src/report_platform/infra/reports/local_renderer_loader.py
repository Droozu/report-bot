from __future__ import annotations

from pathlib import Path
from typing import Any

from report_platform.utils.load_module_from_path import load_module_from_path


def load_local_renderer(path: Path, callable_name: str) -> Any:
    module = load_module_from_path(path, f"local_renderer_{path.stem}")
    return getattr(module, callable_name)
