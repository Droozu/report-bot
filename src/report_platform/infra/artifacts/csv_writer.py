from __future__ import annotations

from pathlib import Path

import pandas as pd

from report_platform.models.report import CsvOptions
from report_platform.utils.files import ensure_parent_dir


def write_csv(df: pd.DataFrame, path: Path, options: CsvOptions) -> Path:
    ensure_parent_dir(path)
    df.to_csv(
        path,
        sep=options.delimiter,
        encoding=options.encoding,
        index=options.include_index,
    )
    return path
