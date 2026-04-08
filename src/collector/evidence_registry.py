"""Evidence registry — attach, validate, and query provenance metadata on data points."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.shared.models import Evidence


class EvidenceRegistry:
    """In-memory registry of evidence records attached to collected data points."""

    def __init__(self) -> None:
        self._records: list[dict[str, Any]] = []

    def register(self, metric_id: str, evidence: Evidence) -> None:
        """Attach an evidence record to a named metric."""
        self._records.append({"metric_id": metric_id, **evidence.model_dump()})

    def get(self, metric_id: str) -> list[dict[str, Any]]:
        """Return all evidence records for a given metric."""
        return [r for r in self._records if r["metric_id"] == metric_id]

    def list_missing_evidence(self, required_metrics: list[str]) -> list[str]:
        """Return metric IDs that have zero evidence records."""
        registered = {r["metric_id"] for r in self._records}
        return [m for m in required_metrics if m not in registered]

    def list_conflicts(self) -> list[dict[str, Any]]:
        """Return metrics that have both public and manual sources (potential conflicts)."""
        from collections import defaultdict
        by_metric: dict[str, set[str]] = defaultdict(set)
        for r in self._records:
            by_metric[r["metric_id"]].add(r["source_type"])
        return [
            {"metric_id": mid, "source_types": list(types)}
            for mid, types in by_metric.items()
            if len(types) > 1
        ]

    def all_records(self) -> list[dict[str, Any]]:
        return list(self._records)
