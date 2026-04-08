"""Cost-Plus pricing — unit_cost × (1 + target_margin)."""

from __future__ import annotations

from typing import Any

from src.shared.interfaces import PricingMethod


class CostPlusPricing(PricingMethod):
    method_name = "cost_plus"

    def __init__(self, default_margin: float = 0.30) -> None:
        self.default_margin = default_margin

    def is_applicable(self, market_context: dict[str, Any]) -> bool:
        costs = market_context.get("internal_costs", {})
        return costs.get("total_unit_cost", 0) > 0

    def calculate(self, segment_id: str, market_context: dict[str, Any]) -> dict[str, Any]:
        costs = market_context["internal_costs"]
        unit_cost = costs["total_unit_cost"]

        # Use industry benchmark margin if available, else default
        benchmarks = market_context.get("industry_benchmarks", {})
        margin = benchmarks.get("avg_gross_margin", self.default_margin)

        price = round(unit_cost * (1 + margin), 2)

        return {
            "calculated_price": price,
            "formula": "unit_cost × (1 + margin)",
            "inputs_used": {
                "unit_cost": unit_cost,
                "margin": margin,
                "margin_source": "industry_benchmark" if "avg_gross_margin" in benchmarks else "default",
            },
            "rationale": (
                f"Cost-plus at {margin:.0%} margin on unit cost {unit_cost}. "
                f"Margin sourced from {'industry benchmark' if 'avg_gross_margin' in benchmarks else 'default assumption'}."
            ),
        }
