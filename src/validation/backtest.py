"""Backtester — apply proposed prices to historical periods and compare outcomes."""

from __future__ import annotations

from typing import Any

import numpy as np


class Backtester:
    """Simple backtesting: given historical price-volume pairs, evaluate how the proposed price
    would have performed in each period."""

    def run(
        self,
        proposed_price: float,
        historical_prices: list[float],
        historical_volumes: list[float],
        elasticity: float = 1.0,
    ) -> dict[str, Any]:
        """Backtest the proposed price against historical observations.

        Returns coverage rate (proportion of periods within 10% of actual),
        average deviation, and estimated volume impact.
        """
        if not historical_prices:
            return {"periods_tested": 0, "coverage_rate": 0, "avg_deviation": 0}

        actual = np.array(historical_prices)
        deviations = (proposed_price - actual) / actual
        abs_dev = np.abs(deviations)
        within_10pct = int(np.sum(abs_dev <= 0.10))

        # Estimate volume impact using constant elasticity
        volumes = np.array(historical_volumes) if historical_volumes else np.ones(len(actual))
        price_ratios = proposed_price / actual
        estimated_volumes = volumes * (price_ratios ** (-elasticity))
        avg_volume_change = float(np.mean((estimated_volumes - volumes) / volumes))

        return {
            "periods_tested": len(actual),
            "coverage_rate": round(within_10pct / len(actual), 4),
            "avg_deviation": round(float(np.mean(deviations)), 4),
            "avg_abs_deviation": round(float(np.mean(abs_dev)), 4),
            "estimated_avg_volume_change": round(avg_volume_change, 4),
        }
