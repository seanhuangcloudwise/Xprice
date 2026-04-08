"""Dynamic pricing — demand/seasonality/elasticity-driven price adjustment."""

from __future__ import annotations

from typing import Any

from src.shared.interfaces import PricingMethod


class DynamicPricing(PricingMethod):
    method_name = "dynamic"

    def __init__(self, base_method: str = "cost_plus") -> None:
        self.base_method = base_method

    def is_applicable(self, market_context: dict[str, Any]) -> bool:
        signals = market_context.get("demand_signals", {})
        return bool(signals.get("elasticity_estimate"))

    def calculate(self, segment_id: str, market_context: dict[str, Any]) -> dict[str, Any]:
        signals = market_context.get("demand_signals", {})
        elasticity = signals.get("elasticity_estimate", 1.0)
        trend = signals.get("trend_direction", "stable")
        seasonality = signals.get("seasonality_pattern", "flat")

        # Start from cost-plus baseline
        unit_cost = market_context.get("internal_costs", {}).get("total_unit_cost", 0)
        benchmarks = market_context.get("industry_benchmarks", {})
        base_margin = benchmarks.get("avg_gross_margin", 0.30)
        base_price = unit_cost * (1 + base_margin) if unit_cost > 0 else 0

        # Demand multiplier: growing → premium, declining → discount
        demand_multipliers = {"growing": 1.10, "stable": 1.00, "declining": 0.90}
        demand_mult = demand_multipliers.get(trend, 1.0)

        # Elasticity adjustment: inelastic → can charge more; elastic → must be conservative
        elasticity_factor = 1.0
        if elasticity < 1.0:
            elasticity_factor = 1.0 + (1.0 - elasticity) * 0.15  # up to +15% premium
        elif elasticity > 1.5:
            elasticity_factor = 1.0 - (elasticity - 1.5) * 0.10  # discount for high elasticity

        price = round(base_price * demand_mult * elasticity_factor, 2)

        return {
            "calculated_price": price,
            "formula": "base_price × demand_multiplier × elasticity_factor",
            "inputs_used": {
                "base_price": round(base_price, 2),
                "demand_trend": trend,
                "demand_multiplier": demand_mult,
                "elasticity": elasticity,
                "elasticity_factor": round(elasticity_factor, 4),
                "seasonality_pattern": seasonality,
            },
            "rationale": (
                f"Dynamic: base {base_price:.0f} × demand({trend})={demand_mult} "
                f"× elasticity({elasticity})={elasticity_factor:.2f} → {price}."
            ),
        }
