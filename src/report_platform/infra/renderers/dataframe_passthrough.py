from __future__ import annotations

import pandas as pd


def render(df: pd.DataFrame, *, options: dict, context: dict) -> pd.DataFrame:
    return df.copy()
