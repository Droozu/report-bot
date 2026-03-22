"""Модели декларативного описания отчета, его параметров и доставки"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import Field, model_validator

from .base import StrictModel
from .enums import OutputFormat, ParameterType


class ReportParameter(StrictModel):
    """
        Описание одного входного параметра отчета.

    Args:
        name: Имя параметра.
        type: Тип параметра.
        required: Обязателен ли параметр.
        default: Значение по умолчанию.
        description: Человекочитаемое описание параметра.
        choices: Список допустимых значений для типа choice.

    Returns:
        Экземпляр параметра отчета.
    """
    name: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    type: ParameterType = ParameterType.STRING
    required: bool = True
    default: Any = None
    description: str | None = None
    choices: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_choice_parameter(self) -> "ReportParameter":
        """
            Проверяет, что для параметров типа choice определены допустимые значения,
            и что для остальных типов эти значения не заданы.
        args:
            self: Экземпляр ReportParameter для валидации.

        returns:
            self: Валидированный экземпляр ReportParameter.
        """
        if self.type == ParameterType.CHOICE and not self.choices:
            raise ValueError(
                f"Параметр '{self.name}' типа 'choice' должен определять допустимые значения"
            )
        if self.type != ParameterType.CHOICE and self.choices:
            raise ValueError(
                f"Параметр '{self.name}' имеет допустимые значения, "
                f"но не является 'choice'"
            )
        return self


class QueryGuardPolicy(StrictModel):
    """
        Политика безопасности SQL-запроса.

    Args:
        enabled: Включен ли SQL guard.
        allow_with: Разрешены ли запросы с WITH.
        deny_keywords: Запрещенные ключевые слова.

    Returns:
        Экземпляр политики SQL guard.
    """
    enabled: bool = True
    allow_with: bool = True
    deny_keywords: list[str] = Field(default_factory=list)


class QuerySpec(StrictModel):
    """
        Спецификация выполнения SQL-запроса для отчета.

    Args:
        file: Имя файла с SQL.
        placeholders_order: Порядок positional-плейсхолдеров.
        fetch_size: Размер выборки курсора.
        timeout_seconds: Таймаут выполнения запроса.
        guard: Политика проверки SQL.

    Returns:
        Экземпляр спецификации SQL-запроса.
    """
    file: Path = Path("query.sql")
    placeholders_order: list[str] = Field(default_factory=list)
    fetch_size: int = Field(default=10_000_000, ge=1)
    timeout_seconds: int | None = Field(default=None, ge=1)
    guard: QueryGuardPolicy = Field(default_factory=QueryGuardPolicy)


class RenderSpec(StrictModel):
    """
        Спецификация рендеринга результата отчета.

    Args:
        local_file: Локальный файл рендера.
        callable: Имя вызываемой функции рендера.
        package_fallback: Рендер-функция по умолчанию из пакета.
        options: Дополнительные опции рендера.

    Returns:
        Экземпляр спецификации рендеринга.
    """
    isDefault: bool = False
    local_file: Path | None = Path("render.py")
    callable: str = "render"
    package_fallback: str
    options: dict[str, Any] = Field(default_factory=dict)


class CsvOptions(StrictModel):
    """
        Настройки формирования CSV.

    Args:
        delimiter: Разделитель колонок.
        encoding: Кодировка выходного файла.
        include_index: Включать индекс DataFrame.

    Returns:
        Экземпляр настроек CSV.
    """
    delimiter: str = ";"
    encoding: str = "utf-8-sig"
    include_index: bool = False


class XlsxOptions(StrictModel):
    """
        Настройки формирования XLSX.

    Args:
        sheet_name: Имя листа.
        freeze_panes: Позиция закрепления областей.
        auto_filter: Включить автофильтр.
        auto_width: Автоподбор ширины колонок.

    Returns:
        Экземпляр настроек XLSX.
    """
    sheet_name: str = "Report"
    freeze_panes: str | None = "A2"
    auto_filter: bool = True
    auto_width: bool = True


class OutputSpec(StrictModel):
    """
        Параметры выходного артефакта отчета.

    Args:
        format: Формат выходного файла.
        filename_template: Шаблон имени файла.
        csv: Параметры CSV.
        xlsx: Параметры XLSX.

    Returns:
        Экземпляр спецификации output.
    """
    format: OutputFormat = OutputFormat.XLSX
    filename_template: str
    csv: CsvOptions = Field(default_factory=CsvOptions)
    xlsx: XlsxOptions = Field(default_factory=XlsxOptions)


class TelegramDeliverySpec(StrictModel):
    """
        Параметры доставки отчета в Telegram.

    Args:
        enabled: Включена ли доставка в Telegram.
        chat_ids: Список целевых чатов.
        caption_template: Шаблон подписи к файлу.
        send_as_document: Отправлять как документ.
        disable_notification: Отправлять без уведомлений.

    Returns:
        Экземпляр спецификации Telegram-доставки.
    """
    enabled: bool = True
    chat_ids: list[int] = Field(default_factory=list)
    caption_template: str | None = None
    send_as_document: bool = True
    disable_notification: bool = False


class MatrixDeliverySpec(StrictModel):
    """
        Параметры доставки отчета в Matrix.

    Args:
        enabled: Включена ли доставка в Matrix.
        room_ids: Список целевых комнат.
        message_template: Шаблон текста сообщения.

    Returns:
        Экземпляр спецификации Matrix-доставки.
    """
    enabled: bool = True
    room_ids: list[str] = Field(default_factory=list)
    message_template: str | None = None


class DeliverySpec(StrictModel):
    """
        Настройки каналов доставки отчета.

    Args:
        telegram: Параметры Telegram-доставки.
        matrix: Параметры Matrix-доставки.

    Returns:
        Экземпляр настроек доставки.
    """
    telegram: TelegramDeliverySpec = Field(default_factory=TelegramDeliverySpec)
    matrix: MatrixDeliverySpec = Field(default_factory=MatrixDeliverySpec)


class NotificationSpec(StrictModel):
    """
        Настройки уведомлений о результате выполнения отчета.

    Args:
        notify_admin_on_failure: Уведомлять администратора при ошибке.
        notify_admin_on_success: Уведомлять администратора при успехе.

    Returns:
        Экземпляр настроек уведомлений.
    """
    notify_admin_on_failure: bool = True
    notify_admin_on_success: bool = False


class ScheduleSpec(StrictModel):
    """
        Параметры расписания автоматического запуска отчета.

    Args:
        cron: Cron-выражение запуска.
        timezone: Часовой пояс расписания.

    Returns:
        Экземпляр настроек расписания.
    """
    cron: str | None = None
    timezone: str = "Europe/Moscow"


class RuntimeSpec(StrictModel):
    """
        Runtime-настройки выполнения отчета.

    Args:
        fail_on_empty: Считать пустой результат ошибкой.
        cleanup_local_artifact: Удалять локальный файл после доставки.
        max_rows: Ограничение числа строк результата.

    Returns:
        Экземпляр runtime-настроек.
    """
    fail_on_empty: bool = False
    cleanup_local_artifact: bool = False
    max_rows: int | None = Field(default=None, ge=1)


class ReportDefinition(StrictModel):
    """
        Полное декларативное описание отчета.

    Args:
        api_version: Версия схемы.
        id: Идентификатор отчета.
        name: Название отчета.
        enabled: Включен ли отчет.
        description: Описание отчета.
        tags: Набор тегов.
        source: Идентификатор источника данных.
        parameters: Описание входных параметров.
        query: Спецификация SQL-запроса.
        render: Спецификация рендеринга.
        output: Параметры формирования артефакта.
        delivery: Каналы доставки.
        notifications: Настройки уведомлений.
        schedule: Настройки расписания.
        runtime: Runtime-настройки.

    Returns:
        Экземпляр определения отчета.
    """
    api_version: int = 1
    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    name: str
    enabled: bool = True
    description: str | None = None
    tags: list[str] = Field(default_factory=list)
    source: str

    parameters: list[ReportParameter] = Field(default_factory=list)
    query: QuerySpec
    render: RenderSpec
    output: OutputSpec
    delivery: DeliverySpec = Field(default_factory=DeliverySpec)
    notifications: NotificationSpec = Field(default_factory=NotificationSpec)
    schedule: ScheduleSpec | None = None
    runtime: RuntimeSpec = Field(default_factory=RuntimeSpec)

    @model_validator(mode="after")
    def validate_parameter_mapping(self) -> "ReportDefinition":
        """
        Проверяет согласованность между определением параметров отчета и плейсхолдерами
        в SQL-запросе,гарантируя, что все плейсхолдеры имеют соответствующие определения
        параметров, и что имена параметров уникальны.

        args:
            self: Экземпляр ReportDefinition для валидации.
            Должен содержать список параметров и спецификацию SQL-запроса.
        returns:
            self: Валидированный экземпляр ReportDefinition, если все проверки пройдены успешно.
        """
        parameter_names = [item.name for item in self.parameters]
        if len(parameter_names) != len(set(parameter_names)):
            raise ValueError("Имена параметров должны быть уникальными")
        parameter_set = set(parameter_names)
        for placeholder in self.query.placeholders_order:
            if placeholder not in parameter_set:
                raise ValueError(
                    f"Placeholder у запроса '{placeholder}' не определен в параметрах"
                )
        return self
