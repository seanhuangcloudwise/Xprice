"""Consensus scoring — aggregate multi-model challenges by topic and compute agreement."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

ESCALATION_CONSENSUS_THRESHOLD = 0.6
ESCALATION_SEVERITY_THRESHOLD = "high"

_SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def compute_consensus(reviews: list[dict[str, Any]]) -> dict[str, Any]:
    """Group challenges by topic across models, compute consensus scores.

    Returns conflict_summary dict ready for the llm-challenges artifact.
    """
    total_models = len(reviews)
    if total_models == 0:
        return {"conflict_topics": [], "overall_consensus_score": 0, "escalation_required": False}

    # Collect all concerns by topic
    topic_models: dict[str, list[dict]] = defaultdict(list)
    for review in reviews:
        model = review.get("model", "unknown")
        for concern in review.get("concerns", []):
            topic = concern.get("topic", "unspecified")
            topic_models[topic].append({"model": model, **concern})

    conflict_topics = []
    any_escalation = False

    for topic, entries in topic_models.items():
        models_raising = list({e["model"] for e in entries})
        consensus = len(models_raising) / total_models
        max_sev = max(entries, key=lambda e: _SEVERITY_ORDER.get(e.get("severity", "low"), 0))["severity"]
        requires_escalation = (
            consensus >= ESCALATION_CONSENSUS_THRESHOLD
            and _SEVERITY_ORDER.get(max_sev, 0) >= _SEVERITY_ORDER.get(ESCALATION_SEVERITY_THRESHOLD, 2)
        )
        if requires_escalation:
            any_escalation = True

        conflict_topics.append({
            "topic": topic,
            "consensus_score": round(consensus, 2),
            "max_severity": max_sev,
            "models_raising": models_raising,
            "requires_escalation": requires_escalation,
        })

    # Sort by consensus descending
    conflict_topics.sort(key=lambda c: c["consensus_score"], reverse=True)

    overall = sum(c["consensus_score"] for c in conflict_topics) / len(conflict_topics) if conflict_topics else 0

    return {
        "conflict_topics": conflict_topics,
        "overall_consensus_score": round(overall, 2),
        "escalation_required": any_escalation,
    }
