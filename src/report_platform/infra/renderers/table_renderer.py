from __future__ import annotations

import pandas as pd


def render_dataframe(df: pd.DataFrame, *, options: dict, context: dict) -> pd.DataFrame:
    result = df.copy()
    rename_map = options.get("rename_columns", {})
    sort_by = [column for column in options.get("sort_by", []) if column in result.columns]
    if rename_map:
        result = result.rename(columns=rename_map)
    if sort_by:
        result = result.sort_values(sort_by).reset_index(drop=True)
    return result
