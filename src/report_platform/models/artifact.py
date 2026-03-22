from pathlib import Path

from pydantic import Field

from .base import StrictModel
from .enums import OutputFormat


class ArtifactRef(StrictModel):
    """Ссылка на артефакт, сгенерированный отчетом, который может быть сохранен на диск, отправлен по сети и т.д.
    Содержит метаданные для идентификации и обработки артефакта.

    args:
        format: формат артефакта (например, CSV, JSON, XLSX)
        path: путь к файлу артефакта
        filename: имя файла артефакта
        row_count: количество строк в артефакте
        size_bytes: размер артефакта в байтах

    returns:
        ArtifactRef: объект, содержащий информацию об артефакте, который может быть использ
    """
    format: OutputFormat
    path: Path
    filename: str
    row_count: int = Field(default=0, ge=0)
    size_bytes: int | None = Field(default=None, ge=0)
