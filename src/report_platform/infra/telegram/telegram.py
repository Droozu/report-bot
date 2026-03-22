from __future__ import annotations

import logging
from pathlib import Path

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from report_platform.config.settings import TelegramSettings
from report_platform.models.telegram import TelegramDeliveryReceipt

logger = logging.getLogger(__name__)


class TelegramBotClient:

    def __init__(self, settings: TelegramSettings) -> None:
        self.settings = settings
        if settings.bot_token is None:
            raise ValueError("telegram.bot_token не задан")
        self._base = f"{settings.api_base_url}/bot{settings.bot_token.get_secret_value()}"

    def send_document(
        self,
        chat_id: int,
        file_path: Path,
        caption: str | None = None,
        disable_notification: bool = False,
    ) -> TelegramDeliveryReceipt:
        retry_cfg = self.settings.retry

        @retry(
            stop=stop_after_attempt(retry_cfg.attempts),
            wait=wait_exponential(
                multiplier=retry_cfg.wait_seconds,
                max=retry_cfg.max_wait_seconds,
            ),
            reraise=True,
        )
        def _send() -> TelegramDeliveryReceipt:
            url = f"{self._base}/sendDocument"
            data: dict[str, object] = {
                "chat_id": chat_id,
                "disable_notification": disable_notification,
                "parse_mode": self.settings.parse_mode,
            }
            if caption:
                data["caption"] = caption
            with file_path.open("rb") as fh:
                response = requests.post(
                    url,
                    data=data,
                    files={"document": fh},
                    timeout=(
                        self.settings.connect_timeout_seconds,
                        self.settings.read_timeout_seconds,
                    ),
                )
            response.raise_for_status()
            payload = response.json()
            if not payload.get("ok"):
                raise RuntimeError(
                    f"Telegram API error: {payload.get('description', 'unknown')}"
                )
            message_id: int | None = payload.get("result", {}).get("message_id")
            logger.debug("Доставлен документ в chat_id=%s message_id=%s", chat_id, message_id)
            return TelegramDeliveryReceipt(chat_id=chat_id, message_id=message_id, ok=True)

        return _send()
