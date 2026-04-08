"""Summary renderer — generate human-readable pricing summary from final recommendation."""

from __future__ import annotations

from typing import Any


def render_text_summary(recommendation: dict[str, Any]) -> str:
    """Render a plain-text executive summary from a final-recommendation artifact."""
    lines = []
    lines.append(f"=== PRICING RECOMMENDATION: {recommendation.get('product', 'N/A')} ===")
    lines.append(f"Currency: {recommendation.get('currency', 'N/A')}")
    lines.append("")

    for seg_id, seg in recommendation.get("segment_recommendations", {}).items():
        lines.append(f"📊 {seg_id}")
        lines.append(f"   Recommended price : {seg['recommended_price']}")
        lines.append(f"   Acceptable range  : {seg['acceptable_range']['floor']} – {seg['acceptable_range']['ceiling']}")
        lines.append(f"   Primary method    : {seg['primary_methodology']}")
        lines.append(f"   Confidence        : {seg['confidence']}")
        lines.append(f"   Risk level        : {seg['risk_level']}")
        if seg.get("was_modified"):
            lines.append(f"   ⚠ Modified: {seg['modification_reason']}")
        lines.append("")

    summary = recommendation.get("decision_summary", {})
    if summary.get("challenges_addressed"):
        lines.append("✅ Challenges addressed:")
        for c in summary["challenges_addressed"]:
            lines.append(f"   - {c['topic']}: {c['resolution']}")
    if summary.get("challenges_deferred"):
        lines.append("ℹ️  Challenges deferred:")
        for c in summary["challenges_deferred"]:
            lines.append(f"   - {c['topic']}: {c['reason']}")

    lines.append("")
    plan = recommendation.get("monitoring_plan", {})
    lines.append(f"Review cadence: {plan.get('review_cadence', 'N/A')}")
    lines.append(f"Rollback conditions: {', '.join(plan.get('rollback_conditions', []))}")

    approval = recommendation.get("approval", {})
    lines.append(f"\nApproval status: {approval.get('status', 'pending')}")

    return "\n".join(lines)
