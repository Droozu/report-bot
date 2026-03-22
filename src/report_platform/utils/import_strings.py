from __future__ import annotations

import importlib
from typing import Any


def import_from_string(import_string: str) -> Any:
    module_name, attr_name = import_string.split(":", maxsplit=1)
    module = importlib.import_module(module_name)
    return getattr(module, attr_name)
