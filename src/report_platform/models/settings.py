"""Модели настроек приложения, определяющие структуру и валидацию конфигурационных параметров."""
from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator

from .base import StrictModel


class AppMetaSettings(StrictModel):
    """
    Метаданные приложения.
    Args:
        name (str): Название приложения.
        env (Literal["local", "dev", "test", "stage", "prod"]): Окружение,
        в котором запущено приложение. По умолчанию "prod".
        timezone (str): Часовой пояс приложения. По умолчанию "Europe/Moscow".
        debug (bool): Флаг включения режима отладки. По умолчанию False.
    Returns:
        AppMetaSettings: Экземпляр класса с метаданными приложения.
    """

    name: str = "report_platform"
    env: Literal["local", "dev", "test", "stage", "prod"] = "prod"
    timezone: str = "Europe/Moscow"
    debug: bool = False


class PathSettings(StrictModel):
    """Параметры, связанные с файловой системой.

    Включает директории для отчетов, состояния, временных файлов,
    артефактов и логов. Также содержит валидацию путей.

    Args:
        reports_dir (Path): Директория для сохранения отчетов. По умолчанию "./reports".
        state_dir (Path): Директория для хранения состояния приложения. По умолчанию "./state".
        runtime_dir (Path): Директория времени выполнения. По умолчанию "./runtime".
        artifacts_dir (Path): Директория для артефактов. По умолчанию "./runtime/artifacts".
        temp_dir (Path): Временная директория. По умолчанию "./runtime/tmp".
        logs_dir (Path): Директория для логов. По умолчанию "./logs".
        reports_list_file (Path): Файл со списком отчетов. По умолчанию "./state/reports_list.yaml".

    Returns:
        PathSettings: Экземпляр класса с параметрами файловой системы.
    """

    reports_dir: Path = Path("./reports")
    state_dir: Path = Path("./state")
    runtime_dir: Path = Path("./runtime")
    artifacts_dir: Path = Path("./runtime/artifacts")
    temp_dir: Path = Path("./runtime/tmp")
    logs_dir: Path = Path("./logs")
    reports_list_file: Path = Path("./state/reports_list.yaml")

    @model_validator(mode="after")
    def normalize_paths(self) -> "PathSettings":
        """
        Нормализует пути конфигурации, разворачивая ~ и преобразуя их в абсолютные пути.

        Метод расширяет пользовательский каталог (~) во всех путях параметров класса:
        - reports_dir: директория отчётов
        - state_dir: директория состояния
        - runtime_dir: директория времени выполнения
        - artifacts_dir: директория артефактов
        - temp_dir: временная директория
        - logs_dir: директория логов
        - reports_list_file: файл списка отчётов

        args:
            self: экземпляр класса PathSettings с исходными путями

        returns:
            PathSettings: текущий экземпляр класса с нормализованными путями.
        """
        object.__setattr__(self, "reports_dir", self.reports_dir.expanduser())
        object.__setattr__(self, "state_dir", self.state_dir.expanduser())
        object.__setattr__(self, "runtime_dir", self.runtime_dir.expanduser())
        object.__setattr__(self, "artifacts_dir", self.artifacts_dir.expanduser())
        object.__setattr__(self, "temp_dir", self.temp_dir.expanduser())
        object.__setattr__(self, "logs_dir", self.logs_dir.expanduser())
        object.__setattr__(
            self, "reports_list_file", self.reports_list_file.expanduser()
        )
        return self


class FirebirdSourceSettings(StrictModel):
    """Настройки подключения к Firebird.

    Включает параметры подключения, таймауты и параметры сессии.

    Args:
        host (str): Адрес хоста Firebird.
        port (int): Порт подключения. По умолчанию 3050.
        database (str): Путь к файлу базы данных.
        user (str): Имя пользователя для подключения.
        password (SecretStr): Пароль для подключения.
        charset (str): Кодировка символов. По умолчанию "UTF8".
        role (str | None): Роль базы данных. По умолчанию None.
        read_only (bool): Флаг режима только чтение. По умолчанию True.
        connect_timeout_seconds (int): Таймаут подключения в секундах. По умолчанию 15.
        statement_timeout_seconds (int): Таймаут выполнения запроса в секундах. По умолчанию 300.

    Returns:
        FirebirdSourceSettings: Экземпляр класса с настройками подключения к Firebird.
    """

    host: str
    port: int = Field(default=3050, ge=1, le=65535)
    database: str
    user: str
    password: SecretStr
    charset: str = "UTF8"
    role: str | None = None
    read_only: bool = True
    connect_timeout_seconds: int = Field(default=15, ge=1)
    statement_timeout_seconds: int = Field(default=300, ge=1)

    @field_validator("charset")
    @classmethod
    def uppercase_charset(cls, value: str) -> str:
        """Преобразует значение charset в верхний регистр
        для обеспечения согласованности.

        Args:
            value (str): Кодировка символов.

        Returns:
            str: Кодировка в верхнем регистре.
        """
        return value.upper()


class DatabaseSettings(StrictModel):
    """Настройки базы данных,
    включая определение источников данных и выбор источника по умолчанию.

    Args:
        default_source (str): Имя источника по умолчанию. По умолчанию "red_db".
        sources (dict[str, FirebirdSourceSettings]): Словарь доступных источников данных.

    Returns:
        DatabaseSettings: Экземпляр класса с настройками базы данных.
    """

    default_source: str = "red_db"
    sources: dict[str, FirebirdSourceSettings]

    @model_validator(mode="after")
    def validate_default_source(self) -> "DatabaseSettings":
        """
        Проверяет, что default_source присутствует в списке источников.

        Args:
            self: Экземпляр класса DatabaseSettings.

        Returns:
            DatabaseSettings: Возвращает текущий экземпляр класса для цепочки вызовов.

        Raises:
            ValueError: Если значение default_source не содержится в списке sources.
        """
        if self.default_source not in self.sources:
            raise ValueError(
                f"database.default_source='{self.default_source}' отсутствует в database.sources"
            )
        return self


class SqlGuardSettings(StrictModel):
    """Настройки для SQL Guard - механизма защиты от опасных SQL запросов.

    Включают:
        флаг включения,
        разрешающую настройку allow_with,
        список запрещенных ключевых слов.

    Args:
        enabled (bool): Флаг включения SQL Guard. По умолчанию True.
        allow_with (bool): Разрешить использование WITH запросов. По умолчанию True.
        deny_keywords (list[str]): Список запрещенных SQL ключевых слов.

    Returns:
        SqlGuardSettings: Экземпляр класса с настройками SQL Guard.
    """

    enabled: bool = True
    allow_with: bool = True
    deny_keywords: list[str] = Field(
        default_factory=lambda: [
            "insert",
            "update",
            "delete",
            "merge",
            "alter",
            "drop",
            "truncate",
            "execute",
            "execute statement",
            "create",
            "grant",
            "revoke",
        ]
    )

    @field_validator("deny_keywords")
    @classmethod
    def normalize_keywords(cls, value: list[str]) -> list[str]:
        """Нормализует список запрещенных ключевых слов.

        Удаляет лишние пробелы, приводит к нижнему регистру,
        удаляет дубликаты и сортирует.
        """
        normalized = [item.strip().lower() for item in value if item.strip()]
        if not normalized:
            raise ValueError("sql_guard.deny_keywords must not be empty")
        return sorted(set(normalized))


class ExecutionSettings(StrictModel):
    """Настройки выполнения отчетов.

    Включают формат вывода, обработку пустых результатов,
    очистку временных файлов и максимальный размер датафрейма.

    Args:
        default_output_format (Literal["csv", "xlsx"]): Формат вывода по умолчанию.
        По умолчанию "xlsx".
        default_fail_on_empty (bool): Флаг для отказа при пустых результатах. По умолчанию False.
        cleanup_temp_files (bool): Флаг очистки временных файлов. По умолчанию True.
        max_dataframe_rows (int): Максимальное количество строк датафрейма. По умолчанию 1_000_000.

    Returns:
        ExecutionSettings: Экземпляр класса с настройками выполнения отчетов.
    """

    default_output_format: Literal["csv", "xlsx"] = "xlsx"
    default_fail_on_empty: bool = False
    cleanup_temp_files: bool = True
    max_dataframe_rows: int = Field(default=1_000_000, ge=1)


class LoggingSettings(StrictModel):
    """Настройки логирования приложения.

    Включают уровень логирования, формат вывода, параметры файлового логирования
    и настройки отображения трассировок ошибок.

    Args:
        level (Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]): Уровень логирования.
        По умолчанию "INFO".
        json_output (bool): Флаг вывода логов в формате JSON. По умолчанию False.
        file_enabled (bool): Флаг включения логирования в файл. По умолчанию True.
        file_path (Path): Путь к файлу логирования. По умолчанию "./logs/app.log".
        rich_tracebacks (bool): Флаг включения форматированного отображения трассировок.
        По умолчанию True.

    Returns:
        LoggingSettings: Экземпляр класса с настройками логирования приложения.
    """

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    json_output: bool = Field(default=False, alias="json")
    file_enabled: bool = True
    file_path: Path = Path("./logs/app.log")
    rich_tracebacks: bool = True

    @model_validator(mode="after")
    def normalize_file_path(self) -> "LoggingSettings":
        """Нормализует путь к файлу логирования, разворачивая ~ и преобразуя в абсолютный путь.

        Returns:
            LoggingSettings: текущий экземпляр класса с нормализованным путем.
        """
        object.__setattr__(self, "file_path", self.file_path.expanduser())
        return self


class ReportsRegistrySettings(StrictModel):
    """Настройки реестра отчетов.

    Включают опции для автоматического обнаружения отчетов и сохранения отключенных отчетов.

    Args:
        auto_discover_from_reports_dir (bool): Флаг автоматического обнаружения отчетов.
        По умолчанию True.
        keep_disabled_reports (bool): Флаг сохранения отключенных отчетов.
        По умолчанию True.

    Returns:
        ReportsRegistrySettings: Экземпляр класса с настройками реестра отчетов.
    """

    auto_discover_from_reports_dir: bool = True
    keep_disabled_reports: bool = True


class RetrySettings(StrictModel):
    """Настройки повторных попыток для сетевых операций.

    Args:
        attempts: количество попыток подключения
        wait_seconds: время ожидания между попытками в секундах
        max_wait_seconds: максимальное время ожидания в секундах

    Returns:
        RetrySettings: Экземпляр настроек повторных попыток.
    """
    attempts: int = Field(default=4, ge=1, le=10)
    wait_seconds: float = Field(default=2.0, ge=0)
    max_wait_seconds: float = Field(default=20.0, ge=0)


class MatrixAuthSettings(StrictModel):
    """
    Модель настроек аутентификации для подключения к Matrix серверу.

    Атрибуты:
        homeserver (str): URL домашнего сервера Matrix.
            По умолчанию: "https://matrix.example.ru"
        user_id (str): Идентификатор пользователя в формате MXID (@username:homeserver).
            По умолчанию: "@bot:matrix.example.ru"
        access_token (SecretStr | None): Токен доступа для аутентификации.
            По умолчанию: None
        password (SecretStr | None): Пароль для аутентификации.
            По умолчанию: None
        device_id (str | None): Идентификатор устройства.
            По умолчанию: None

    Валидаторы:
        normalize_homeserver: Удаляет завершающий слэш из URL домашнего сервера.
        validate_user_id: Проверяет корректность MXID (должен начинаться с "@" и содержать ":").
        validate_auth: Проверяет, что установлен либо токен доступа, либо пароль.

    Возвращает:
        MatrixAuthSettings: Объект с валидированными настройками аутентификации.

    Вызывает:
        ValueError: Если user_id не соответствует формату MXID или не установлены
        access_token и password.
    """
    homeserver: str | None = None
    user_id: str | None = None
    access_token: SecretStr | None = None
    password: SecretStr | None = None
    device_id: str | None = None

    # @field_validator("homeserver")
    # @classmethod
    # def normalize_homeserver(cls, value: SecretStr | None) -> SecretStr | None:
    #     """
    #     Нормализует URL домашнего сервера.

    #     Удаляет завершающий слэш из URL домашнего сервера, если он присутствует.

    #     Args:
    #         value: URL домашнего сервера.

    #     Returns:
    #         str: Нормализованный URL домашнего сервера без завершающего слэша.
    #     """
    #     return value.rstrip("/")

    # @field_validator("user_id")
    # @classmethod
    # def validate_user_id(cls, value: SecretStr | None) -> SecretStr | None:
    #     """
    #     Проверяет корректность идентификатора пользователя Matrix (MXID).

    #     MXID должен начинаться с символа "@" и содержать двоеточие ":".

    #     Args:
    #         value (str): Идентификатор пользователя в формате MXID.

    #     Returns:
    #         str: Проверенный и валидный идентификатор пользователя.

    #     Raises:
    #         ValueError: Если значение не соответствует формату MXID
    #         (не начинается с "@" или не содержит ":").
    #     """
    #     if not value.startswith("@") or ":" not in value:
    #         raise ValueError(
    #             "matrix.auth.user_id должен быть валидным MXID, например @name:messenger.red-soft.ru"
    #         )
    #     return value

    @model_validator(mode="after")
    def validate_auth(self) -> "MatrixAuthSettings":
        """
        Проверяет, что установлен либо токен доступа, либо пароль для аутентификации.

        Args:
            self: Экземпляр MatrixAuthSettings.

        Returns:
            MatrixAuthSettings: Экземпляр текущего объекта после валидации.

        Raises:
            ValueError: Если не установлены ни access_token, ни password.
        """
        if self.access_token is None and self.password is None:
            raise ValueError(
                "Установите либо matrix.auth.access_token, либо matrix.auth.password"
            )
        return self


class MatrixHtmlSettings(StrictModel):
    """
    Настройки обработки HTML для сообщений Matrix.

    Args:
        enabled (bool): Включить обработку HTML. По умолчанию True.
        sanitize (bool): Санитизировать HTML-теги. По умолчанию True.
        convert_newlines_to_br (bool): Конвертировать переводы строк в <br> теги. По умолчанию True.
        edit_before_send (bool): Редактировать сообщение перед отправкой. По умолчанию True.
        fallback_plaintext (bool): Использовать простой текст в качестве резервного варианта.
        По умолчанию True.
        allowed_tags (list[str]): Список разрешённых HTML-тегов. По умолчанию содержит теги
        форматирования, ссылок, списков и цитат.

    Returns:
        MatrixHtmlSettings: Объект с настройками обработки HTML для сообщений Matrix.
    """
    enabled: bool = True
    sanitize: bool = True
    convert_newlines_to_br: bool = True
    edit_before_send: bool = True
    fallback_plaintext: bool = True
    allowed_tags: list[str] = Field(
        default_factory=lambda: [
            "b",
            "strong",
            "i",
            "em",
            "u",
            "s",
            "code",
            "pre",
            "a",
            "br",
            "p",
            "ul",
            "ol",
            "li",
            "blockquote",
        ]
    )


class MatrixMessageSettings(StrictModel):
    """
    Настройки сообщений для отправки в Matrix.

    Args:
        default_msgtype: Тип сообщения по умолчанию. Может быть "m.notice" (уведомление)
            или "m.text" (текстовое сообщение). По умолчанию "m.notice".
        disable_notifications: Отключить уведомления при отправке сообщений.
            По умолчанию False.
        send_messages: Разрешить отправку текстовых сообщений. По умолчанию True.
        send_files: Разрешить отправку файлов. По умолчанию True.
        max_caption_length: Максимальная длина описания (подписи) к сообщению.
            Значение от 1 до 20000 символов. По умолчанию 4000.

    Returns:
        MatrixMessageSettings: Объект с настройками для отправки сообщений в Matrix.
    """
    default_msgtype: Literal["m.notice", "m.text"] = "m.notice"
    disable_notifications: bool = False
    send_messages: bool = True
    send_files: bool = True
    max_caption_length: int = Field(default=4000, ge=1, le=20000)


class MatrixUploadSettings(StrictModel):
    """Настройки загрузки файлов в Matrix.

    Args:
        max_file_size_mb (int): Максимальный размер файла в мегабайтах. По умолчанию 50.
        detect_mime (bool): Определять MIME-тип файла. По умолчанию True.

    Returns:
        MatrixUploadSettings: Объект с настройками загрузки файлов в Matrix.
    """
    max_file_size_mb: int = Field(default=50, ge=1, le=500)
    detect_mime: bool = True


class MatrixSettings(StrictModel):
    """Настройки интеграции с Matrix - протоколом для обмена сообщениями и данными.

    Args:
        enabled (bool): Включить интеграцию с Matrix. По умолчанию True.
        auth (MatrixAuthSettings): Настройки аутентификации для Matrix.
        room_ids (list[str]): Список идентификаторов Matrix комнат для отправки сообщений.
        connect_timeout_seconds (int): Таймаут подключения в секундах. По умолчанию 10.

    Returns:
        MatrixSettings: Объект с настройками интеграции с Matrix.
    """
    enabled: bool = True
    auth: MatrixAuthSettings = Field(default_factory=MatrixAuthSettings)
    room_ids: list[str] = Field(default_factory=list)

    connect_timeout_seconds: int = Field(default=10, ge=1)
    read_timeout_seconds: int = Field(default=120, ge=1)
    verify_ssl: bool = True

    html: MatrixHtmlSettings = Field(default_factory=MatrixHtmlSettings)
    message: MatrixMessageSettings = Field(default_factory=MatrixMessageSettings)
    upload: MatrixUploadSettings = Field(default_factory=MatrixUploadSettings)
    retry: RetrySettings = Field(default_factory=RetrySettings)

    @field_validator("room_ids")
    @classmethod
    def validate_room_ids(cls, value: list[str]) -> list[str]:
        """
        Валидирует идентификаторы Matrix комнат.

        Проверяет, что каждый элемент в списке идентификаторов комнат является корректным MXID,
        начинающимся с символа '!'.

        Аргументы:
            value: Список строк, содержащий идентификаторы Matrix комнат для проверки.

        Возвращает:
            list[str]: Исходный список идентификаторов комнат, если все элементы валидны.

        Вызывает:
            ValueError: Если любой идентификатор комнаты не начинается с '!' или имеет
                       неправильный формат (ожидается формат вроде !abcdef:example.com).
        """
        for room_id in value:
            if not room_id.startswith("!"):
                raise ValueError(
                    "Каждый matrix.room_ids item должен быть идентификатором комнаты, например !abcdef:example.com"
                )
        return value


class TelegramSettings(StrictModel):
    """Настройки интеграции с Telegram для отправки отчетов.

    Args:
        bot_token (SecretStr | None): Токен бота Telegram. По умолчанию None.
        api_base_url (str): Базовый URL API Telegram. По умолчанию "https://api.telegram.org".
        default_chat_ids (list[int]): Список идентификаторов чатов по умолчанию для отправки
        сообщений.
        admin_chat_ids (list[int]): Список идентификаторов чатов администраторов.
        parse_mode (Literal["HTML", "MarkdownV2", "None"]): Режим парсинга сообщений.
        По умолчанию "HTML".
        disable_notification (bool): Отключить уведомления при отправке сообщений.
        По умолчанию False.
        connect_timeout_seconds (int): Таймаут подключения в секундах. По умолчанию 10.
        read_timeout_seconds (int): Таймаут чтения в секундах. По умолчанию 120.
        retry (RetrySettings): Настройки повторных попыток.

    Returns:
        TelegramSettings: Объект с настройками интеграции с Telegram.
    """
    bot_token: SecretStr | None = None
    api_base_url: str = "https://api.telegram.org"
    default_chat_ids: list[int] = Field(default_factory=list)
    admin_chat_ids: list[int] = Field(default_factory=list)
    parse_mode: Literal["HTML", "MarkdownV2", "None"] = "HTML"
    disable_notification: bool = False
    connect_timeout_seconds: int = Field(default=10, ge=1)
    read_timeout_seconds: int = Field(default=120, ge=1)
    retry: RetrySettings = Field(default_factory=RetrySettings)

    @field_validator("api_base_url")
    @classmethod
    def strip_trailing_slash(cls, value: str) -> str:
        """Удаляет завершающий слэш из URL API Telegram, если он присутствует.
        Args:
            value:
                URL API Telegram.
            Returns:
                str: Нормализованный URL API Telegram без завершающего слэша.
            """
        return value.rstrip("/")
