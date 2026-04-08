"""Recommendation builder — assemble the final-recommendation artifact from all upstream results."""

from __future__ import annotations

from typing import Any


class RecommendationBuilder:
    """Build the final-recommendation artifact by synthesizing upstream artifacts."""

    def build(
        self,
        proposal: dict[str, Any],
        validation: dict[str, Any],
        challenges: dict[str, Any],
        market_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Produce the payload for final-recommendation (excluding envelope fields)."""
        segment_recs = {}
        proposals = proposal.get("segment_proposals", {})
        seg_validations = validation.get("segment_results", {})
        conflict_topics = challenges.get("conflict_summary", {}).get("conflict_topics", [])
        escalation_topics = {ct["topic"] for ct in conflict_topics if ct.get("requires_escalation")}

        for seg_id, seg_data in proposals.items():
            original_price = seg_data.get("recommended_price", 0)
            val_result = seg_validations.get(seg_id, {})
            was_modified = False
            modification_reason = ""
            rec_price = original_price

            # If validation predicted a notably different price and challenges flagged it, adjust
            predicted = val_result.get("predicted_price", 0)
            if predicted > 0 and abs(predicted - original_price) / max(original_price, 1) > 0.10:
                # Blend toward predicted if there are escalation-worthy challenges
                if escalation_topics:
                    rec_price = round((original_price + predicted) / 2, 2)
                    was_modified = True
                    modification_reason = (
                        f"Blended original ({original_price}) with regression-predicted ({predicted}) "
                        f"due to escalation-worthy challenges: {list(escalation_topics)}"
                    )

            band = seg_data.get("price_band", {})
            confidence = seg_data.get("confidence", 0.5)
            verdict = val_result.get("verdict", "conditional_pass")

            risk_level = "low"
            if verdict == "fail" or validation.get("high_risk"):
                risk_level = "high"
            elif verdict == "conditional_pass":
                risk_level = "medium"

            segment_recs[seg_id] = {
                "recommended_price": rec_price,
                "acceptable_range": {
                    "floor": band.get("floor", rec_price * 0.9),
                    "ceiling": band.get("ceiling", rec_price * 1.1),
                },
                "primary_methodology": self._pick_primary_method(seg_data),
                "original_proposal_price": original_price,
                "was_modified": was_modified,
                "modification_reason": modification_reason,
                "confidence": confidence,
                "risk_level": risk_level,
            }

        # Decision summary
        addressed = []
        deferred = []
        for ct in conflict_topics:
            entry = {"topic": ct["topic"]}
            if ct.get("requires_escalation"):
                addressed.append({**entry, "resolution": "Price adjusted via blend", "price_impact": "moderate"})
            else:
                deferred.append({**entry, "reason": f"Low consensus ({ct['consensus_score']}) or low severity"})

        unresolved = sum(1 for ct in conflict_topics if ct.get("requires_escalation") and ct["topic"] not in {a["topic"] for a in addressed})

        return {
            "product": proposal.get("product", ""),
            "currency": proposal.get("currency", "CNY"),
            "segment_recommendations": segment_recs,
            "decision_summary": {
                "rationale": "Final recommendation synthesized from strategy, validation, and multi-LLM review.",
                "challenges_addressed": addressed,
                "challenges_deferred": deferred,
                "unresolved_high_severity": unresolved,
            },
            "monitoring_plan": {
                "kpis": ["revenue_per_segment", "conversion_rate", "competitive_win_rate", "margin"],
                "review_cadence": "monthly",
                "rollback_conditions": [
                    "Win rate drops below 30% for 2 consecutive weeks",
                    "Margin falls below cost floor",
                    "Major competitor price change > 15%",
                ],
                "escalation_triggers": [
                    "Market disruption event",
                    "New entrant below penetration floor",
                ],
            },
            "approval": {"status": "pending"},
        }

    @staticmethod
    def _pick_primary_method(seg_data: dict) -> str:
        results = seg_data.get("methodology_results", {})
        if not results:
            return "unknown"
        # Pick method whose price is closest to the recommended price
        rec = seg_data.get("recommended_price", 0)
        best = min(results.items(), key=lambda kv: abs(kv[1].get("calculated_price", 0) - rec))
        return best[0]
