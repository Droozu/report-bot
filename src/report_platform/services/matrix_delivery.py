"""Доставка готовых артефактов отчета в Matrix-комнаты."""

from __future__ import annotations

from report_platform.infra.matrix.matrix import MatrixClient
from report_platform.models.artifact import ArtifactRef
from report_platform.models.matrix import MatrixDeliveryReceipt
from report_platform.models.report import ReportDefinition
from report_platform.models.settings import MatrixSettings


class MatrixDeliveryService:
    """Сервис отправки файлов отчета в Matrix-комнаты.

    Args:
        settings: Настройки интеграции Matrix.

    Returns:
        Экземпляр сервиса доставки Matrix.
    """

    def __init__(self, settings: MatrixSettings) -> None:
        """Инициализирует клиент доставки Matrix.

        Args:
            settings: Настройки Matrix для отправки.

        Returns:
            None.
        """
        self.client = MatrixClient(settings)
        self.settings = settings

    def deliver(
        self,
        report: ReportDefinition,
        artifact: ArtifactRef,
        parameters: dict[str, object],
        extra_context: dict[str, object] | None = None,
    ) -> list[MatrixDeliveryReceipt]:
        """Отправляет артефакт отчета во все целевые комнаты Matrix.

        Args:
            report: Определение отчета с правилами доставки.
            artifact: Сформированный файл артефакта.
            parameters: Параметры запуска отчета для шаблона сообщения.
            extra_context: Дополнительные переменные для шаблона (например, execution_time_seconds).

        Returns:
            Список квитанций о доставке по комнатам.
        """
        spec = report.delivery.matrix
        if not spec.enabled:
            return []

        room_ids = spec.room_ids or self.settings.room_ids
        if not room_ids:
            return []

        message_text = None

        if spec.message_template:
            context: dict[str, object] = dict(parameters)
            context["row_count"] = artifact.row_count
            context["filename"] = artifact.filename
            if extra_context:
                context.update(extra_context)
            message_text = spec.message_template.format(**context)


        receipts: list[MatrixDeliveryReceipt] = []
        for room_id in room_ids:
            receipt: MatrixDeliveryReceipt = self.client.send_message(
                room_id=room_id,
                text=message_text or artifact.filename,
            )
            receipts.append(receipt)
            receipt: MatrixDeliveryReceipt = self.client.send_file(
                room_id=room_id,
                file_path=artifact.path,
                caption=artifact.filename,
            )
            receipts.append(receipt)

        return receipts
