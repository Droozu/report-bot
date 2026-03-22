import importlib.util
from pathlib import Path
from types import ModuleType


def load_module_from_path(path: Path, module_name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Ошибка при загрузке модуля из {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
