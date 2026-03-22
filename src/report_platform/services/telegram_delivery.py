"""Доставка готовых артефактов отчета в Telegram-чаты."""

from __future__ import annotations

from report_platform.infra.telegram.telegram import TelegramBotClient
from report_platform.models.artifact import ArtifactRef
from report_platform.models.report import ReportDefinition
from report_platform.models.settings import TelegramSettings
from report_platform.models.telegram import TelegramDeliveryReceipt


class TelegramDeliveryService:
    """Сервис отправки файлов отчета в Telegram.
    Args:
        settings: Настройки интеграции Telegram.
    Returns:
        Экземпляр сервиса доставки Telegram.
    """
    def __init__(self, settings: TelegramSettings) -> None:
        """Инициализирует клиент доставки Telegram.
        Args:
            settings: Настройки Telegram для отправки.
        Returns:
            None.
        """
        self.client = TelegramBotClient(settings)
        self.settings: TelegramSettings = settings

    def deliver(
        self,
        report: ReportDefinition,
        artifact: ArtifactRef,
        parameters: dict[str, object],
        extra_context: dict[str, object] | None = None,
    ) -> list[TelegramDeliveryReceipt]:
        """Отправляет артефакт отчета во все целевые чаты.

        Args:
            report: Определение отчета с правилами доставки.
            artifact: Сформированный файл артефакта.
            parameters: Параметры запуска отчета для шаблона подписи.
            extra_context: Дополнительные переменные для шаблона (например, execution_time_seconds).

        Returns:
            Список квитанций о доставке по чатам.
        """
        spec = report.delivery.telegram
        if not spec.enabled:
            return []
        chat_ids = spec.chat_ids or self.settings.admin_chat_ids
        caption = None
        if spec.caption_template:
            context: dict[str, object] = dict(parameters)
            context["row_count"] = artifact.row_count
            context["filename"] = artifact.filename
            if extra_context:
                context.update(extra_context)
            caption = spec.caption_template.format(**context)

        receipts: list[TelegramDeliveryReceipt] = []
        for chat_id in chat_ids:
            receipts.append(
                self.client.send_document(
                    chat_id=chat_id,
                    file_path=artifact.path,
                    caption=caption,
                    disable_notification=spec.disable_notification,
                )
            )
        return receipts
