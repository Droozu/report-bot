"""Работа с файлом реестра отчетов: чтение, сохранение, синхронизация и удаление."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Literal

import yaml

from report_platform.models.registry import ReportRegistryItem, ReportsRegistry
from report_platform.services.report_catalog import discover_report_dirs


class ReportRegistryService:
    """Сервис управления состоянием реестра отчетов.

    Args:
        reports_dir: Директория с папками отчетов.
        registry_path: Путь к файлу реестра.

    Returns:
        Экземпляр сервиса работы с реестром.
    """

    def __init__(self, reports_dir: Path, registry_path: Path) -> None:
        """Инициализирует сервис путями к источнику отчетов и файлу реестра.

        Args:
            reports_dir: Директория с отчетами.
            registry_path: Путь к YAML-файлу реестра.

        Returns:
            None.
        """
        self.reports_dir = reports_dir
        self.registry_path = registry_path

    def _resolve_delivery_visibility(
        self,
        report_dir: Path,
        channel: Literal["telegram", "matrix"],
        fallback: bool = True,
    ) -> bool:
        """Читает флаг delivery.<channel>.enabled из report.yaml.

        Args:
            report_dir: Директория отчета.
            channel: Канал доставки (telegram или matrix).
            fallback: Значение по умолчанию при отсутствии/ошибке чтения.

        Returns:
            Значение видимости отчета для выбранного канала.
        """
        report_path = report_dir / "report.yaml"
        if not report_path.exists():
            return fallback

        try:
            raw = yaml.safe_load(report_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            return fallback

        delivery = raw.get("delivery")
        if not isinstance(delivery, dict):
            return fallback

        channel_config = delivery.get(channel)
        if not isinstance(channel_config, dict):
            return fallback

        enabled = channel_config.get("enabled")
        return enabled if isinstance(enabled, bool) else fallback

    def load(self) -> ReportsRegistry:
        """Загружает реестр отчетов из файла.

        Args:
            self: Текущий экземпляр сервиса.

        Returns:
            Загруженный объект реестра отчетов.
        """
        if not self.registry_path.exists():
            return ReportsRegistry()
        data = yaml.safe_load(self.registry_path.read_text(encoding="utf-8")) or {}
        return ReportsRegistry.model_validate(data)

    def save(self, registry: ReportsRegistry) -> None:
        """Сохраняет реестр отчетов в YAML-файл.

        Args:
            registry: Текущее состояние реестра для сохранения.

        Returns:
            None.
        """
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        self.registry_path.write_text(
            yaml.safe_dump(registry.model_dump(mode="json"), sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )

    def sync_with_reports_dir(self) -> ReportsRegistry:
        """Синхронизирует реестр с текущими папками отчетов на диске.

        Args:
            self: Текущий экземпляр сервиса.

        Returns:
            Обновленный и сохраненный реестр отчетов.
        """
        current = self.load()
        index = {item.report_id: item for item in current.reports}
        print(f"Текущий реестр отчетов: {current}")
        now = datetime.utcnow()

        for report_dir in discover_report_dirs(self.reports_dir):
            report_id = report_dir.name
            existing_item = index.get(report_id)
            visible_in_telegram = self._resolve_delivery_visibility(
                report_dir,
                channel="telegram",
                fallback=(existing_item.visible_in_telegram if existing_item else False),
            )
            visible_in_matrix = self._resolve_delivery_visibility(
                report_dir,
                channel="matrix",
                fallback=(existing_item.visible_in_matrix if existing_item else False),
            )
            if report_id not in index:
                index[report_id] = ReportRegistryItem(
                    report_id=report_id,
                    enabled=True,
                    visible_in_cli=True,
                    visible_in_telegram=visible_in_telegram,
                    visible_in_matrix=visible_in_matrix,
                    added_at=now,
                    updated_at=now,
                )
            else:
                index[report_id].visible_in_telegram = visible_in_telegram
                index[report_id].visible_in_matrix = visible_in_matrix
                index[report_id].updated_at = now

        synced = ReportsRegistry(reports=sorted(index.values(), key=lambda item: item.report_id))
        self.save(synced)
        return synced

    def delete(self, report_id: str) -> ReportsRegistry:
        """Удаляет отчет из реестра по идентификатору.

        Args:
            report_id: Идентификатор отчета для удаления.

        Returns:
            Обновленный реестр после удаления записи.
        """
        registry = self.load()
        if not any(item.report_id == report_id for item in registry.reports):
            raise KeyError(report_id)
        registry.reports = [item for item in registry.reports if item.report_id != report_id]
        self.save(registry)
        return registry
