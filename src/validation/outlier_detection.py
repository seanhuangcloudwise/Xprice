"""Outlier detection — flag proposed prices that are statistical outliers."""

from __future__ import annotations

from typing import Any

import numpy as np


class OutlierDetector:
    """Detect whether a proposed price is an outlier relative to a reference distribution."""

    def __init__(self, iqr_multiplier: float = 1.5) -> None:
        self.iqr_multiplier = iqr_multiplier

    def detect(self, proposed_price: float, reference_prices: list[float]) -> dict[str, Any]:
        """Check if *proposed_price* is an outlier using the IQR method."""
        if len(reference_prices) < 4:
            return {"is_outlier": False, "reason": "insufficient_data", "detail": {}}

        arr = np.array(reference_prices)
        q1, q3 = float(np.percentile(arr, 25)), float(np.percentile(arr, 75))
        iqr = q3 - q1
        lower_bound = q1 - self.iqr_multiplier * iqr
        upper_bound = q3 + self.iqr_multiplier * iqr
        is_outlier = proposed_price < lower_bound or proposed_price > upper_bound

        return {
            "is_outlier": is_outlier,
            "reason": "outside_iqr_bounds" if is_outlier else "within_bounds",
            "detail": {
                "q1": round(q1, 2),
                "q3": round(q3, 2),
                "iqr": round(iqr, 2),
                "lower_bound": round(lower_bound, 2),
                "upper_bound": round(upper_bound, 2),
                "proposed_price": proposed_price,
            },
        }
