from __future__ import annotations

import pandas as pd


def render_summary(df: pd.DataFrame, *, options: dict, context: dict) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    return pd.DataFrame(
        [
            {
                "row_count": len(df.index),
                "column_count": len(df.columns),
            }
        ]
    )
