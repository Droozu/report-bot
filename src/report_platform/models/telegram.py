"""Модели отчета доставки для канала Telegram."""

from .base import StrictModel


class TelegramDeliveryReceipt(StrictModel):
    """
        Отчет о доставке сообщения или файла в Telegram.

    Args:
        chat_id: Идентификатор Telegram-чата.
        message_id: Идентификатор отправленного сообщения.
        ok: Флаг успешной отправки.

    Returns:
        Экземпляр отчета доставки Telegram.
    """
    chat_id: int
    message_id: int | None = None
    ok: bool = True
