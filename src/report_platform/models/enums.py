from enum import StrEnum


class OutputFormat(StrEnum):
    CSV = "csv"
    XLSX = "xlsx"


class ParameterType(StrEnum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    CHOICE = "choice"


class TriggerSource(StrEnum):
    CLI = "cli"
    TELEGRAM = "telegram"
    SCHEDULER = "scheduler"


class DeliveryChannel(StrEnum):
    TELEGRAM = "telegram"
