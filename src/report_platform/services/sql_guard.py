"""Проверка SQL-запросов на соответствие политике только чтения."""

from __future__ import annotations

import re

from report_platform.exceptions.sql import SqlSafetyError
from report_platform.models.report import QueryGuardPolicy

_COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_COMMENT_LINE_RE = re.compile(r"--.*?$", re.MULTILINE)
_STRING_RE = re.compile(r"'([^']|'')*'")


def _strip_comments_and_literals(sql: str) -> str:
    """Удаляет комментарии и строковые литералы перед проверкой SQL.

    Args:
        sql: Исходный текст SQL-запроса.

    Returns:
        Очищенный SQL-текст без комментариев и литералов.
    """
    without_blocks = _COMMENT_BLOCK_RE.sub(" ", sql)
    without_lines = _COMMENT_LINE_RE.sub(" ", without_blocks)
    return _STRING_RE.sub("''", without_lines)


def validate_read_only_sql(sql: str, policy: QueryGuardPolicy) -> None:
    """Проверяет, что SQL-запрос безопасен и не нарушает политику guard.

    Args:
        sql: Текст SQL-запроса.
        policy: Настройки политики безопасности SQL.

    Returns:
        None.
    """
    if not policy.enabled:
        return

    cleaned = _strip_comments_and_literals(sql).strip().lower()
    if not cleaned:
        raise SqlSafetyError("SQL text is empty")

    first_token = cleaned.split(maxsplit=1)[0]
    if first_token not in {"select", "with"}:
        raise SqlSafetyError(
            "Only SELECT and WITH statements are allowed when SQL guard is enabled"
        )
    if first_token == "with" and not policy.allow_with:
        raise SqlSafetyError("WITH statements are disabled by SQL guard policy")

    for keyword in policy.deny_keywords:
        if re.search(rf"\b{re.escape(keyword.lower())}\b", cleaned):
            raise SqlSafetyError(f"Forbidden SQL keyword detected: {keyword}")
