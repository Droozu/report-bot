"""Конфигурация приложения"""
import os
from functools import lru_cache
from pathlib import Path

from dotenv import dotenv_values
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from report_platform.config.loader import load_yaml_file
from report_platform.models.settings import (
    AppMetaSettings,
    DatabaseSettings,
    ExecutionSettings,
    FirebirdSourceSettings,
    LoggingSettings,
    MatrixSettings,
    PathSettings,
    ReportsRegistrySettings,
    SqlGuardSettings,
    TelegramSettings,
)


class AppSettings(BaseSettings):
    """
    Параметры приложения.
    Основная конфигурация хранится в YAML файле.
    Секреты и переменные окружения задаются через .env файл
    и переменные окружения, которые можно использовать в YAML
    с помощью подстановки ${VAR_NAME}.
    args:
        app: Общая информация о приложении.
        paths: Пути к директориям и файлам, используемым приложением.
        database: Настройки подключения к базам данных.
        telegram: Настройки интеграции с Telegram.
        matrix: Настройки интеграции с Matrix.
        sql_guard: Настройки политики безопасности SQL-запросов.
        execution: Настройки выполнения отчетов.
        logging: Настройки логирования.
        reports_registry: Настройки реестра отчетов.
    returns:
        Экземпляр AppSettings с загруженной конфигурацией.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
        case_sensitive=False,
    )

    app: AppMetaSettings = Field(default_factory=AppMetaSettings)
    paths: PathSettings = Field(default_factory=PathSettings)
    database: DatabaseSettings
    matrix: MatrixSettings
    telegram: TelegramSettings = Field(default_factory=TelegramSettings)
    sql_guard: SqlGuardSettings = Field(default_factory=SqlGuardSettings)
    execution: ExecutionSettings = Field(default_factory=ExecutionSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    reports_registry: ReportsRegistrySettings = Field(
        default_factory=ReportsRegistrySettings
    )

    @model_validator(mode="after")
    def validate_cross_section_consistency(self) -> "AppSettings":
        """
        Проверяет согласованность между различными разделами конфигурации,
        например, что default_source в разделе database настроен как read_only,
        и что путь к reports_list_file находится внутри state_dir.
        args:
            self: Экземпляр AppSettings для валидации.
        returns:
            self: Валидированный экземпляр AppSettings.
        """
        default_source = self.database.sources[self.database.default_source]
        if not default_source.read_only:
            raise ValueError(
                "database.default_source должен быть настроен как read_only=true"
            )

        if self.paths.reports_list_file.parent != self.paths.state_dir:
            raise ValueError(
                "paths.reports_list_file должен находиться внутри paths.state_dir"
            )
        return self

    def ensure_runtime_dirs(self) -> None:
        """Создает необходимые директории для работы приложения, если они не существуют.
        args:
            self: Экземпляр AppSettings, для которого нужно создать директории.

        returns:
            None. Директории создаются на диске, экземпляр AppSettings не изменяется.
        """
        for path in (
            self.paths.reports_dir,
            self.paths.state_dir,
            self.paths.runtime_dir,
            self.paths.artifacts_dir,
            self.paths.temp_dir,
            self.paths.logs_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)

    @property
    def default_db(self) -> FirebirdSourceSettings:
        return self.database.sources[self.database.default_source]

    @staticmethod
    def _env_bool(name: str, default: bool, env: dict[str, str | None]) -> bool:
        raw = env.get(name) or os.getenv(name)
        if raw is None:
            return default
        return raw.strip().lower() in {"1", "true", "yes", "on"}

    def get_db_source(self, source_name: str) -> FirebirdSourceSettings:
        """Возвращает источник БД по имени из YAML или собирает его из env."""
        print(f"Получение источника БД '{self.database}'")
        if source_name in self.database.sources:
            return self.database.sources[source_name]
        env: dict[str, str | None] = {
            **dotenv_values(".env"),
            **os.environ,
        }
        env_prefix = source_name.upper().replace("-", "_")
        def get(key: str, default: str | None = None) -> str | None:
            return env.get(key) or default

        host: str | None = get(f"DB_{env_prefix}_HOST")
        database: str | None = get(f"DB_{env_prefix}_DATABASE") or get(f"DB_{env_prefix}_ALIAS")
        user: str | None = get(f"DB_{env_prefix}_USER")
        password: str | None = get(f"DB_{env_prefix}_PASSWORD")
        port = int(get(f"DB_{env_prefix}_PORT") or self.default_db.port)
        charset: str=get(f"DB_{env_prefix}_CHARSET") or self.default_db.charset
        role: str | None=get(f"DB_{env_prefix}_ROLE") or self.default_db.role
        read_only: bool=self._env_bool(f"DB_{env_prefix}_READ_ONLY", True, env) or self.default_db.read_only
        connect_timeout_seconds=int(
            get(f"DB_{env_prefix}_CONNECT_TIMEOUT_SECONDS") or self.default_db.connect_timeout_seconds
        )
        statement_timeout_seconds=int(
            get(f"DB_{env_prefix}_STATEMENT_TIMEOUT_SECONDS") or self.default_db.statement_timeout_seconds
        )


        if not host or not database or not user or password is None:
            raise KeyError(
                f"Source '{source_name}' не найден в database.sources и "
                f"необходимые переменные окружения отсутствуют для префикса DB_{env_prefix}_*"
            )

        return FirebirdSourceSettings(
            host=host,
            database=database,
            user=user,
            password=SecretStr(password),
            port=port,
            charset=charset,
            role=role,
            read_only=read_only,
            connect_timeout_seconds=connect_timeout_seconds,
            statement_timeout_seconds=statement_timeout_seconds,
        )

    @property
    def room_ids(self) -> list[str]:
        return self.matrix.room_ids



def resolve_config_path(config_path: str | Path | None = None) -> Path:
    """
    Определяет путь к YAML файлу конфигурации.
    Порядок приоритетов:
    1. Аргумент config_path функции load_settings.
    2. Переменная окружения APP_CONFIG_FILE.
    3. Файл config/app.yaml в текущей директории.
    args:
        config_path: Необязательный путь к YAML файлу конфигурации.
    returns:
        Путь к YAML файлу конфигурации.
    """
    if config_path is not None:
        return Path(config_path)
    env_path = os.getenv("APP_CONFIG_FILE")
    if env_path:
        return Path(env_path)
    return Path("config/app.yaml")


def load_settings(config_path: str | Path | None = None) -> AppSettings:
    """Загружает конфигурацию приложения из YAML файла и возвращает экземпляр AppSettings.
    args:
        config_path: Необязательный путь к YAML файлу конфигурации. Если не указан, будет использован APP_CONFIG_FILE из окружения или config/app.yaml по умолчанию.
    returns:
        Экземпляр AppSettings с загруженной конфигурацией.
        """
    path: Path = resolve_config_path(config_path)
    raw = load_yaml_file(path)
    settings = AppSettings(**raw)
    settings.ensure_runtime_dirs()
    return settings


@lru_cache(maxsize=4)
def get_settings(config_path: str | Path | None = None) -> AppSettings:
    """
    Возвращает кэшированный экземпляр AppSettings, загруженный из YAML файла.
    Аргумент config_path используется для определения пути к YAML файлу конфигурации.
    Параметр config_path имеет тот же приоритет, что и в функции load_settings
    (прямой аргумент > APP_CONFIG_FILE > config/app.yaml).
    args:
        config_path: Необязательный путь к YAML файлу конфигурации для загрузки
    returns:
        Кэшированный экземпляр AppSettings."""
    key = str(resolve_config_path(config_path))
    return load_settings(key)
