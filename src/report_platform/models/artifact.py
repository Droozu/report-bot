"""Модели артефактов, создаваемых при выполнении отчетов"""
from pathlib import Path

from pydantic import Field

from .base import StrictModel
from .enums import OutputFormat


class ArtifactRef(StrictModel):
    """
        Ссылка на артефакт, сгенерированный отчетом.
    Args:
        format: Формат выходного файла.
        path: Полный путь к файлу артефакта.
        filename: Имя файла артефакта.
        row_count: Количество строк в данных артефакта.
        size_bytes: Размер файла в байтах.
    Returns:
        Экземпляр с метаданными выходного файла.
    """
    format: OutputFormat
    path: Path
    filename: str
    row_count: int = Field(default=0, ge=0)
    size_bytes: int | None = Field(default=None, ge=0)
