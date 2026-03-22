"""Синхронный HTTP-клиент для Matrix Client-Server API."""
from __future__ import annotations

import logging
import mimetypes
import uuid
from pathlib import Path
from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from report_platform.models.matrix import MatrixDeliveryReceipt
from report_platform.models.settings import MatrixSettings

logger = logging.getLogger(__name__)


class MatrixClient:
    """Синхронный HTTP-клиент для Matrix Client-Server API.

    Поддерживает аутентификацию по access_token или паролю (lazy login),
    отправку текстовых сообщений с опциональной HTML-разметкой,
    загрузку файлов в Content Repository и отправку их как m.file-событий.
    Повторные попытки настраиваются через RetrySettings.

    Args:
        settings: Настройки интеграции с Matrix (MatrixSettings).

    Returns:
        Экземпляр клиента Matrix.
    """

    def __init__(self, settings: MatrixSettings) -> None:
        """Инициализирует клиент и сессию requests.

        Если в настройках задан access_token — использует его сразу.
        В противном случае логин по паролю выполняется лениво при первом запросе.

        Args:
            settings: Настройки интеграции с Matrix.

        Returns:
            None.
        """
        self.settings = settings
        self._access_token: str | None = (
            settings.auth.access_token.get_secret_value()
            if settings.auth.access_token else None
        )
        self._base = f"{settings.auth.homeserver}/_matrix/client/v3"
        self._media_base = f"{settings.auth.homeserver}/_matrix/media/v3"
        self._session = requests.Session()
        self._session.verify = settings.verify_ssl


    def _auth_header(self) -> dict[str, str]:
        """Возвращает заголовок Authorization с Bearer-токеном.

        При отсутствии токена выполняет логин по паролю.

        Returns:
            dict[str, str]: Заголовок авторизации.
        """
        if self._access_token is None:
            self._login()
        return {"Authorization": f"Bearer {self._access_token}"}

    def _login(self) -> None:
        """Выполняет логин по паролю и сохраняет полученный access_token.

        Args:
            Нет.

        Returns:
            None.

        Raises:
            RuntimeError: Если password не задан в настройках аутентификации.
            requests.HTTPError: Если сервер вернул ошибку HTTP.
        """
        if self.settings.auth.password is None:
            raise RuntimeError(
                "matrix.auth: отсутствует access_token и password — "
                "аутентификация невозможна"
            )
        url = f"{self._base}/login"
        payload: dict[str, Any] = {
            "type": "m.login.password",
            "identifier": {
                "type": "m.id.user",
                "user": self.settings.auth.user_id,
            },
            "password": self.settings.auth.password.get_secret_value(),
        }
        if self.settings.auth.device_id:
            payload["device_id"] = self.settings.auth.device_id
        response = self._session.post(
            url,
            json=payload,
            timeout=(
                self.settings.connect_timeout_seconds,
                self.settings.read_timeout_seconds,
            ),
        )
        response.raise_for_status()
        data = response.json()
        self._access_token = data["access_token"]
        logger.debug("Matrix login ok, user_id=%s", data.get("user_id"))

    def send_message(
        self,
        room_id: str,
        text: str,
        html: str | None = None,
    ) -> MatrixDeliveryReceipt:
        """Отправляет текстовое сообщение в Matrix-комнату.

        Тип сообщения (m.notice / m.text) определяется настройкой
        message.default_msgtype. Если задан html и html.enabled=True,
        добавляет formatted_body с HTML-разметкой.

        Args:
            room_id: Идентификатор комнаты формата !abc:homeserver.
            text: Тело сообщения в формате plaintext (обязательный fallback).
            html: Опциональное HTML-тело сообщения.

        Returns:
            MatrixDeliveryReceipt: Квитанция с event_id отправленного события.

        Raises:
            requests.HTTPError: Если запрос к Matrix API завершился ошибкой.
        """
        retry_cfg = self.settings.retry

        @retry(
            stop=stop_after_attempt(retry_cfg.attempts),
            wait=wait_exponential(
                multiplier=retry_cfg.wait_seconds,
                max=retry_cfg.max_wait_seconds,
            ),
            reraise=True,
        )
        def _send() -> MatrixDeliveryReceipt:
            content: dict[str, Any] = {
                "msgtype": self.settings.message.default_msgtype,
                "body": text,
            }
            if html and self.settings.html.enabled:
                content["format"] = "org.matrix.custom.html"
                content["formatted_body"] = html
            txn_id = uuid.uuid4().hex
            url = (
                f"{self._base}/rooms/{room_id}"
                f"/send/m.room.message/{txn_id}"
            )
            response = self._session.put(
                url,
                json=content,
                headers=self._auth_header(),
                timeout=(
                    self.settings.connect_timeout_seconds,
                    self.settings.read_timeout_seconds,
                ),
            )
            response.raise_for_status()
            event_id: str | None = response.json().get("event_id")
            logger.debug("Отправлено сообщение room=%s event_id=%s", room_id, event_id)
            return MatrixDeliveryReceipt(room_id=room_id, event_id=event_id, ok=True)

        return _send()

    def send_file(
        self,
        room_id: str,
        file_path: Path,
        caption: str | None = None,
    ) -> MatrixDeliveryReceipt:
        """Загружает файл в Matrix Content Repository и отправляет его как m.file-событие.

        Перед загрузкой проверяет размер файла относительно upload.max_file_size_mb.
        При upload.detect_mime=True определяет MIME-тип по расширению файла.

        Args:
            room_id: Идентификатор комнаты формата !abc:homeserver.
            file_path: Абсолютный путь к загружаемому файлу.
            caption: Отображаемое имя/подпись файла. Если не задан — file_path.name.

        Returns:
            MatrixDeliveryReceipt: Квитанция с event_id отправленного события.

        Raises:
            ValueError: Если размер файла превышает upload.max_file_size_mb.
            requests.HTTPError: Если запрос к Matrix API завершился ошибкой.
        """
        file_size = file_path.stat().st_size
        max_bytes = self.settings.upload.max_file_size_mb * 1024 * 1024
        if file_size > max_bytes:
            raise ValueError(
                f"Файл '{file_path.name}' ({file_size} байт) превышает максимум "
                f"{self.settings.upload.max_file_size_mb} МиБ"
            )

        mime_type = "application/octet-stream"
        if self.settings.upload.detect_mime:
            detected, _ = mimetypes.guess_type(file_path.name)
            if detected:
                mime_type = detected

        retry_cfg = self.settings.retry

        @retry(
            stop=stop_after_attempt(retry_cfg.attempts),
            wait=wait_exponential(
                multiplier=retry_cfg.wait_seconds,
                max=retry_cfg.max_wait_seconds,
            ),
            reraise=True,
        )
        def _send() -> MatrixDeliveryReceipt:
            # 1. Загрузить файл в Content Repository
            upload_url = f"{self._media_base}/upload"
            with file_path.open("rb") as fh:
                upload_resp = self._session.post(
                    upload_url,
                    data=fh,
                    headers={
                        **self._auth_header(),
                        "Content-Type": mime_type,
                    },
                    params={"filename": file_path.name},
                    timeout=(
                        self.settings.connect_timeout_seconds,
                        self.settings.read_timeout_seconds,
                    ),
                )
            upload_resp.raise_for_status()
            mxc_uri: str = upload_resp.json()["content_uri"]
            logger.debug("Загружен файл=%s mxc=%s", file_path.name, mxc_uri)

            # 2. Отправить m.file событие
            content: dict[str, Any] = {
                "msgtype": "m.file",
                "body": caption or file_path.name,
                "url": mxc_uri,
                "info": {
                    "mimetype": mime_type,
                    "size": file_size,
                },
            }
            txn_id = uuid.uuid4().hex
            send_url = (
                f"{self._base}/rooms/{room_id}"
                f"/send/m.room.message/{txn_id}"
            )
            send_resp = self._session.put(
                send_url,
                json=content,
                headers=self._auth_header(),
                timeout=(
                    self.settings.connect_timeout_seconds,
                    self.settings.read_timeout_seconds,
                ),
            )
            send_resp.raise_for_status()
            event_id: str | None = send_resp.json().get("event_id")
            logger.debug("Отправлен файл room=%s event_id=%s", room_id, event_id)
            return MatrixDeliveryReceipt(room_id=room_id, event_id=event_id, ok=True)

        return _send()
