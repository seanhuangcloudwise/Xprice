"""Penetration pricing — low-entry price targeting market share acquisition."""

from __future__ import annotations

from typing import Any

from src.shared.interfaces import PricingMethod


class PenetrationPricing(PricingMethod):
    method_name = "penetration"

    def __init__(self, min_margin: float = 0.05) -> None:
        """*min_margin*: absolute floor margin above cost (default 5%)."""
        self.min_margin = min_margin

    def is_applicable(self, market_context: dict[str, Any]) -> bool:
        costs = market_context.get("internal_costs", {})
        competitors = market_context.get("competitor_prices", [])
        return costs.get("total_unit_cost", 0) > 0 and len(competitors) >= 1

    def calculate(self, segment_id: str, market_context: dict[str, Any]) -> dict[str, Any]:
        unit_cost = market_context["internal_costs"]["total_unit_cost"]
        cost_floor = round(unit_cost * (1 + self.min_margin), 2)

        competitors = market_context.get("competitor_prices", [])
        comp_prices = sorted(c["price"] for c in competitors if c.get("price", 0) > 0)
        lowest_competitor = comp_prices[0] if comp_prices else cost_floor * 2

        # Target: slightly below the cheapest competitor, but above cost floor
        target = round(lowest_competitor * 0.90, 2)
        price = max(cost_floor, target)

        return {
            "calculated_price": price,
            "formula": "max(cost_floor, lowest_competitor × 0.90)",
            "inputs_used": {
                "unit_cost": unit_cost,
                "min_margin": self.min_margin,
                "cost_floor": cost_floor,
                "lowest_competitor": lowest_competitor,
                "target_before_floor": target,
            },
            "rationale": (
                f"Penetration: target 10% below lowest competitor ({lowest_competitor}) = {target}, "
                f"floored at cost + {self.min_margin:.0%} margin = {cost_floor}. Final: {price}."
            ),
        }
