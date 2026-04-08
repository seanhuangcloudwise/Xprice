"""Challenge schema validation and anti-hallucination filtering."""

from __future__ import annotations

from typing import Any


def validate_challenge(concern: dict[str, Any]) -> dict[str, Any]:
    """Validate a single concern dict; return it with a status field.

    A valid challenge must have: topic, severity, evidence_ref, impact_estimate, alternative_suggestion.
    Missing alternative → downgraded to observation.
    Missing evidence_ref → discarded as hallucination.
    """
    topic = concern.get("topic", "")
    severity = concern.get("severity", "low")
    evidence_ref = concern.get("evidence_ref", "")
    impact = concern.get("impact_estimate", "")
    alternative = concern.get("alternative_suggestion", "")

    if not evidence_ref:
        return {**concern, "status": "hallucination_filtered", "reason": "missing evidence_ref"}

    if not alternative:
        return {**concern, "status": "observation", "reason": "missing alternative_suggestion"}

    return {**concern, "status": "valid_challenge"}


def filter_hallucinations(
    concerns: list[dict[str, Any]],
    artifact_paths: set[str],
) -> tuple[list[dict[str, Any]], int]:
    """Filter out concerns whose evidence_ref doesn't exist in the input artifacts.

    *artifact_paths* is the set of valid JSON paths in the input.
    Returns (filtered_concerns, hallucination_count).
    """
    result = []
    hallucination_count = 0

    for concern in concerns:
        validated = validate_challenge(concern)
        if validated["status"] == "hallucination_filtered":
            hallucination_count += 1
            continue

        # Check if the evidence_ref actually exists
        ref = validated.get("evidence_ref", "")
        if ref and artifact_paths and not _path_exists(ref, artifact_paths):
            validated["status"] = "hallucination_filtered"
            validated["reason"] = f"evidence_ref '{ref}' not found in input artifacts"
            hallucination_count += 1
            continue

        result.append(validated)

    return result, hallucination_count


def _path_exists(ref: str, valid_paths: set[str]) -> bool:
    """Check if a JSON path reference (e.g., $.segment_proposals.enterprise) has a prefix match."""
    normalized = ref.lstrip("$").lstrip(".")
    for vp in valid_paths:
        vp_norm = vp.lstrip("$").lstrip(".")
        if vp_norm.startswith(normalized) or normalized.startswith(vp_norm):
            return True
    return False
