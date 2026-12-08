"""Small helpers the notebooks share (pandas). The API client itself is finuties_client.py."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from finuties_client import FinUtiesClient


def frame(payload: Any) -> pd.DataFrame:
    """Rows of a response as a DataFrame ({items: [...]}, {data: [...]} or a bare list)."""
    return pd.DataFrame(FinUtiesClient.rows(payload))


def require_frame(df: pd.DataFrame, required: list[str], min_rows: int = 1) -> None:
    """Stop with a clear message when the data is empty, too short or misses a column."""
    if df.empty:
        raise AssertionError("The response has no rows. Check the parameters or the data freshness.")
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise AssertionError(f"Missing columns {missing}. Got {list(df.columns)}")
    if len(df) < min_rows:
        raise AssertionError(f"Expected at least {min_rows} rows, got {len(df)}")


def require_finite(series: pd.Series, name: str) -> None:
    """Stop when a numeric column has no values or holds inf/NaN after cleaning."""
    valid = pd.to_numeric(series, errors="coerce").dropna()
    if valid.empty:
        raise AssertionError(f"{name} has no numeric values")
    if not np.isfinite(valid.to_numpy()).all():
        raise AssertionError(f"{name} contains non-finite values")
