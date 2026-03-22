from __future__ import annotations

from datetime import date, datetime


def utc_now() -> datetime:
    return datetime.utcnow()


def iso_today() -> str:
    return date.today().isoformat()
