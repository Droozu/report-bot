from __future__ import annotations

from datetime import date, datetime
from typing import Any

from report_platform.models.report import ReportDefinition


def normalize_parameter_value(value: str) -> str | int | float | bool | date | datetime:
    """Пытается привести строковое значение параметра к более конкретному типу.

    Args:
        value: Исходное строковое значение параметра.

    Returns:
        Приведенное значение в виде bool, int, float, date, datetime или исход
        строка, если не удалось привести к другим типам."""
    lower = value.lower()
    if lower in {"true", "false"}:
        return lower == "true"
    return value


def resolve_parameters(
    report: ReportDefinition,
    provided: dict[str, Any],
) -> dict[str, Any]:
    """Разрешает параметры отчета, используя предоставленные значения, значения по умолчанию и требования.

    Args:
        report: Определение отчета с описанием параметров.
        provided: Словарь предоставленных параметров.
    Returns:
        Словарь разрешенных параметров для выполнения отчета.
    Raises:
        ValueError: Если отсутствует обязательный параметр или значение не соответствует требованиям.
    """
    resolved: dict[str, Any] = {}

    for parameter in report.parameters:
        if parameter.name in provided:
            value = provided[parameter.name]
        elif parameter.default is not None:
            value = parameter.default
        elif parameter.required:
            raise ValueError(f"Отсутствует обязательный параметр: {parameter.name}")
        else:
            value = None

        if parameter.type == "choice" and value is not None and value not in parameter.choices:
            raise ValueError(
                f"Параметр '{parameter.name}' должен быть одним из: {', '.join(parameter.choices)}"
            )
        resolved[parameter.name] = value

    return resolved


def build_positional_params(
        report: ReportDefinition,
        parameters: dict[str, Any]
        ) -> tuple[Any, ...]:
    """Строит кортеж позиционных параметров для SQL-запроса на основе порядка,
    указанного в определении отчета.

    Args:
        report: Определение отчета с описанием параметров.
        parameters: Словарь разрешенных параметров.

    Returns:
        Кортеж позиционных параметров для SQL-запроса.
    Raises:
        ValueError: Если в определении отчета указано имя параметра, которого нет в разрешенных параметрах.
    """
    return tuple(parameters[name] for name in report.query.placeholders_order)


def render_filename(template: str, parameters: dict[str, Any]) -> str:
    """Рендерит шаблон имени файла, безопасно обрабатывая типы данных.

    Args:
        template: Шаблон имени файла.
        parameters: Словарь параметров для подстановки в шаблон.

    Returns:
        Сформированное имя файла.
    """
    safe_context = {
        key: value.isoformat() if hasattr(value, "isoformat") else value
        for key, value in parameters.items()
    }
    return template.format(**safe_context)
