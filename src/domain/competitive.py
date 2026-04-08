"""Competitive pricing — position relative to competitor price band."""

from __future__ import annotations

from typing import Any

from src.shared.interfaces import PricingMethod


class CompetitivePricing(PricingMethod):
    method_name = "competitive"

    def __init__(self, position: str = "match") -> None:
        """*position*: 'undercut' (-5%), 'match' (median), 'premium' (+10%)."""
        self.position = position

    def is_applicable(self, market_context: dict[str, Any]) -> bool:
        return len(market_context.get("competitor_prices", [])) >= 1

    def calculate(self, segment_id: str, market_context: dict[str, Any]) -> dict[str, Any]:
        competitors = market_context.get("competitor_prices", [])
        prices = [c["price"] for c in competitors if c.get("price", 0) > 0]

        if not prices:
            return {
                "calculated_price": 0,
                "formula": "N/A — no competitor prices",
                "inputs_used": {"segment_id": segment_id},
                "rationale": "Competitive pricing not applicable: no valid competitor prices.",
            }

        prices_sorted = sorted(prices)
        median = prices_sorted[len(prices_sorted) // 2]
        low, high = prices_sorted[0], prices_sorted[-1]

        offsets = {"undercut": -0.05, "match": 0.0, "premium": 0.10}
        offset = offsets.get(self.position, 0.0)
        price = round(median * (1 + offset), 2)

        return {
            "calculated_price": price,
            "formula": f"competitor_median × (1 + {offset:+.0%})",
            "inputs_used": {
                "competitor_count": len(prices),
                "competitor_low": low,
                "competitor_median": median,
                "competitor_high": high,
                "position": self.position,
                "offset": offset,
            },
            "rationale": (
                f"Competitive {self.position}: median competitor price {median}, "
                f"offset {offset:+.0%} → {price}. Range [{low}–{high}] across {len(prices)} competitors."
            ),
        }
