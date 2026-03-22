"""Описание:
    Базовые модели Pydantic для проекта.

Args:
    Нет.

Returns:
    Модуль с базовым классом строгой модели.
"""

from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Описание:
        Базовый класс строгой модели Pydantic.

    Args:
        Наследники класса используют общую конфигурацию:
        extra='forbid', str_strip_whitespace=True,
        populate_by_name=True, validate_assignment=True.

    Returns:
        Экземпляр модели с запретом лишних полей и строгой валидацией.
    """
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        populate_by_name=True,
        validate_assignment=True,
    )
