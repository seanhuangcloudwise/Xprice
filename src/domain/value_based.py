"""Value-Based pricing — willingness-to-pay adjusted by adoption friction."""

from __future__ import annotations

from typing import Any

from src.shared.interfaces import PricingMethod


class ValueBasedPricing(PricingMethod):
    method_name = "value_based"

    def __init__(self, adoption_discount: float = 0.30) -> None:
        self.adoption_discount = adoption_discount

    def is_applicable(self, market_context: dict[str, Any]) -> bool:
        segments = market_context.get("segments", [])
        return any(s.get("avg_willingness_to_pay", 0) > 0 for s in segments)

    def calculate(self, segment_id: str, market_context: dict[str, Any]) -> dict[str, Any]:
        segment = self._find_segment(segment_id, market_context)
        wtp = segment.get("avg_willingness_to_pay", 0)
        if wtp <= 0:
            return self._not_applicable(segment_id)

        price = round(wtp * (1 - self.adoption_discount), 2)

        return {
            "calculated_price": price,
            "formula": "WTP × (1 - adoption_discount)",
            "inputs_used": {
                "wtp": wtp,
                "adoption_discount": self.adoption_discount,
                "segment_id": segment_id,
            },
            "rationale": (
                f"Value-based: customer WTP {wtp} discounted by {self.adoption_discount:.0%} "
                f"adoption friction to arrive at {price}."
            ),
        }

    @staticmethod
    def _find_segment(segment_id: str, ctx: dict) -> dict:
        for s in ctx.get("segments", []):
            if s.get("segment_id") == segment_id:
                return s
        return {}

    @staticmethod
    def _not_applicable(segment_id: str) -> dict[str, Any]:
        return {
            "calculated_price": 0,
            "formula": "N/A — missing WTP data",
            "inputs_used": {"segment_id": segment_id},
            "rationale": f"Value-based pricing not applicable for {segment_id}: no WTP data.",
        }
