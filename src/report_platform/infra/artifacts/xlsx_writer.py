from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from report_platform.models.report import XlsxOptions
from report_platform.utils.files import ensure_parent_dir


def _auto_fit_columns(path: Path, sheet_name: str) -> None:
    workbook = load_workbook(path)
    worksheet = workbook[sheet_name]
    for column_cells in worksheet.columns:
        values = ["" if cell.value is None else str(cell.value) for cell in column_cells]
        max_length = max((len(value) for value in values), default=0)
        column_letter = column_cells[0].column_letter
        worksheet.column_dimensions[column_letter].width = min(max_length + 2, 60)
    workbook.save(path)


def write_xlsx(df: pd.DataFrame, path: Path, options: XlsxOptions) -> Path:
    ensure_parent_dir(path)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=options.sheet_name, index=False)
    workbook = load_workbook(path)
    worksheet = workbook[options.sheet_name]
    if options.freeze_panes:
        worksheet.freeze_panes = options.freeze_panes
    if options.auto_filter and worksheet.max_row > 1 and worksheet.max_column > 0:
        worksheet.auto_filter.ref = worksheet.dimensions
    workbook.save(path)
    if options.auto_width:
        _auto_fit_columns(path, options.sheet_name)
    return path
