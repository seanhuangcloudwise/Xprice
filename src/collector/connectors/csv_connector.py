"""CSV connector — load market data from CSV files into normalized dicts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


def load_csv(path: Path, *, required_columns: list[str] | None = None) -> list[dict[str, Any]]:
    """Read a CSV file and return a list of row dicts.

    Raises ValueError if any *required_columns* are missing.
    """
    df = pd.read_csv(path)
    if required_columns:
        missing = set(required_columns) - set(df.columns)
        if missing:
            raise ValueError(f"CSV {path.name} missing required columns: {missing}")
    return df.to_dict(orient="records")
