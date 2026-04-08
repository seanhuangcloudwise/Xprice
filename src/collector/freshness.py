"""Freshness checker — flag stale data based on configurable thresholds."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any


# Default freshness thresholds in days, by metric category.
DEFAULT_THRESHOLDS: dict[str, int] = {
    "competitor_price": 14,
    "internal_cost": 60,
    "demand_signal": 7,
    "industry_benchmark": 90,
    "wtp_survey": 90,
}


class FreshnessChecker:
    """Evaluate whether collected data points are still fresh enough to drive pricing."""

    def __init__(self, thresholds: dict[str, int] | None = None, now: datetime | None = None) -> None:
        self.thresholds = thresholds or DEFAULT_THRESHOLDS
        self._now = now or datetime.now(timezone.utc)

    def check(self, metric_category: str, collected_at: datetime) -> dict[str, Any]:
        """Return freshness assessment for a single data point."""
        threshold_days = self.thresholds.get(metric_category, 30)
        age = self._now - collected_at
        age_days = age.days
        is_stale = age_days > threshold_days
        return {
            "metric_category": metric_category,
            "collected_at": collected_at.isoformat(),
            "age_days": age_days,
            "threshold_days": threshold_days,
            "is_stale": is_stale,
        }

    def batch_check(self, items: list[dict[str, Any]]) -> dict[str, list[dict]]:
        """Check a list of items and separate into fresh vs stale.

        Each item must have ``metric_category`` and ``collected_at`` (datetime) keys.
        """
        fresh, stale = [], []
        for item in items:
            result = self.check(item["metric_category"], item["collected_at"])
            (stale if result["is_stale"] else fresh).append({**item, **result})
        return {"fresh": fresh, "stale": stale}
