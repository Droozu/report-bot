from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pandas as pd

from report_platform.models.settings import FirebirdSourceSettings

logger = logging.getLogger(__name__)

try:
    from firebird.driver import connect
except ImportError:  # pragma: no cover - depends on environment
    connect = None  # type: ignore[assignment]


class FirebirdClient:

    def __init__(self, source: FirebirdSourceSettings) -> None:
        self.source = source

    @contextmanager
    def connection(self) -> Iterator[Any]:
        if connect is None:  # pragma: no cover - depends on environment
            raise RuntimeError(
                "firebird-driver не установлен. Установите зависимости проекта."
            )

        dsn = f"{self.source.host}/{self.source.port}:{self.source.database}"
        logger.debug(
            "Подключение к источнику Firebird host=%s db=%s", self.source.host,
            self.source.database
        )
        con = connect(
            dsn,
            user=self.source.user,
            password=self.source.password.get_secret_value(),
            role=self.source.role,
            charset=self.source.charset,
        )
        try:
            yield con
        finally:
            con.close()

    def execute_query_to_dataframe(
        self,
        sql: str,
        params: tuple[Any, ...] = (),
        *,
        timeout_seconds: int | None = None,
        fetch_size: int = 10_000,
    ) -> pd.DataFrame:
        with self.connection() as con:
            cursor = con.cursor()
            if timeout_seconds is not None:
                try:
                    cursor.execute("SET STATEMENT TIMEOUT ?;", (timeout_seconds, ))
                except Exception:
                    logger.debug(
                        "Statement timeout command is not supported by this server/driver"
                    )
            cursor.arraysize = fetch_size
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            columns = [item[0].strip() for item in cursor.description or []]
        return pd.DataFrame(rows, columns=columns)
