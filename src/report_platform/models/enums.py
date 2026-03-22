"""Перечисления, используемые в моделях и сервисах отчетной платформы"""
from enum import StrEnum


class OutputFormat(StrEnum):
    """Описание:
        Допустимые форматы выходных артефактов.

    Args:
        CSV: Формат CSV.
        XLSX: Формат Excel XLSX.

    Returns:
        Значение перечисления формата артефакта.
    """
    CSV = "csv"
    XLSX = "xlsx"


class ParameterType(StrEnum):
    """Описание:
        Поддерживаемые типы параметров отчета.

    Args:
        STRING, INTEGER, FLOAT, BOOLEAN, DATE, DATETIME, CHOICE: Тип параметра.

    Returns:
        Значение перечисления типа параметра.
    """
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    CHOICE = "choice"


class TriggerSource(StrEnum):
    """Описание:
        Источник запуска выполнения отчета.

    Args:
        CLI: Запуск из командной строки.
        TELEGRAM: Запуск из Telegram.
        MATRIX: Запуск из Matrix.
        SCHEDULER: Запуск по расписанию.

    Returns:
        Значение перечисления источника запуска.
    """
    CLI = "cli"
    TELEGRAM = "telegram"
    MATRIX = "matrix"
    SCHEDULER = "scheduler"


class DeliveryChannel(StrEnum):
    """Описание:
        Каналы доставки результата отчета.

    Args:
        TELEGRAM: Доставка в Telegram.
        MATRIX: Доставка в Matrix.

    Returns:
        Значение перечисления канала доставки.
    """
    TELEGRAM = "telegram"
    MATRIX = "matrix"
