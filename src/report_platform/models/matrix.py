"""Модели отчета доставки для канала Matrix"""
from .base import StrictModel


class MatrixDeliveryReceipt(StrictModel):
    """
        Отчет о доставке сообщения или файла в Matrix-комнату.

    Args:
        room_id: Идентификатор Matrix-комнаты.
        event_id: Идентификатор события отправленного сообщения.
        ok: Флаг успешной доставки.
        error: Текст ошибки, если доставка неуспешна.

    Returns:
        Экземпляр отчета доставки Matrix.
    """
    room_id: str
    event_id: str | None = None
    ok: bool = True
    error: str | None = None
