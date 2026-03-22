"""Функции вывода результатов CLI-команд в консоль."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.table import Table

from report_platform.models.execution import RunResult
from report_platform.models.registry import ReportsRegistry

console = Console()


def print_registry(registry: ReportsRegistry, reports_dir: Path) -> None:
    """Печатает в консоль таблицу реестра отчетов.

    Args:
        registry: Текущий реестр отчетов.
        reports_dir: Путь к директории с папками отчетов.

    Returns:
        None.
    """
    table = Table(title="Reports registry")
    table.add_column("Report ID")
    table.add_column("Enabled")
    table.add_column("CLI")
    table.add_column("Telegram")
    table.add_column("Matrix")
    table.add_column("Exists on disk")
    table.add_column("Notes")

    for item in registry.reports:
        exists = (reports_dir / item.report_id).exists()
        table.add_row(
            item.report_id,
            str(item.enabled),
            str(item.visible_in_cli),
            str(item.visible_in_telegram),
            str(item.visible_in_matrix),
            str(exists),
            item.notes or "",
        )
    console.print(table)

def count_deliverys(result: RunResult, delivery_name: str) -> int:
    count = 0
    for item in result.deliveries:
        if item.__class__.__name__ == delivery_name:
            count += 1
    return count



def print_run_result(result: RunResult) -> None:
    """Печатает итог выполнения отчета в удобном для оператора виде.

    Args:
        result: Результат выполнения отчета.

    Returns:
        None.
    """
    matrix_delivery_count = count_deliverys(result, "MatrixDeliveryReceipt")
    telegram_delivery_count = count_deliverys(result, "TelegramDeliveryReceipt")
    if result.success:
        console.print(f"[green]Отчет выполнен успешно:[/green] {result.report_id}")
        console.print(f"Строк: {result.row_count}")
        if result.artifact is not None:
            console.print(f"Артефакт: {result.artifact.path}")
        if result.deliveries:
            if telegram_delivery_count > 0:
                console.print(f"Доставки в Telegram: {telegram_delivery_count}")
            if matrix_delivery_count > 0:
                console.print(f"Доставки в Matrix: {matrix_delivery_count}")
    else:
        console.print(f"[red]Отчет завершился с ошибкой:[/red] {result.report_id}")
        if result.error:
            console.print(result.error)
