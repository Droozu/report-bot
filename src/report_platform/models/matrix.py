"""Отчет о доставке сообщения в Matrix."""
from .base import StrictModel


class MatrixDeliveryReceipt(StrictModel):
    """
    Отчет о доставке сообщения в Matrix.

    args:
    room_id: Идентификатор комнаты Matrix.
    event_id: Идентификатор события сообщения.
    ok: Статус доставки (по умолчанию успешна).
    error: Сообщение об ошибке при доставке.

    return: Квитанция о доставке сообщения в Matrix.
    """
    room_id: str
    event_id: str | None = None
    ok: bool = True
    error: str | None = None
