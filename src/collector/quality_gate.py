"""Quality gate — enforce completeness, evidence, freshness, and consistency before handoff."""

from __future__ import annotations

from typing import Any


class QualityGate:
    """Pre-handoff quality gate for Collector output."""

    REQUIRED_TOP_LEVEL = {"product", "currency", "segments", "internal_costs", "data_quality"}

    def __init__(self, data: dict[str, Any]) -> None:
        self.data = data
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def run_all(self) -> dict[str, Any]:
        """Execute all checks and return summary."""
        self._check_completeness()
        self._check_evidence()
        self._check_data_quality_flags()
        return {
            "passed": len(self.errors) == 0,
            "errors": self.errors,
            "warnings": self.warnings,
        }

    def _check_completeness(self) -> None:
        missing = self.REQUIRED_TOP_LEVEL - set(self.data.keys())
        for field in missing:
            self.errors.append(f"Missing required top-level field: {field}")

        segments = self.data.get("segments", [])
        if not segments:
            self.errors.append("segments array is empty")

        costs = self.data.get("internal_costs", {})
        if costs and costs.get("total_unit_cost", 0) <= 0:
            self.errors.append("internal_costs.total_unit_cost must be > 0")

    def _check_evidence(self) -> None:
        for comp in self.data.get("competitor_prices", []):
            src = comp.get("source")
            if not src or (not src.get("source_url") and src.get("source_type") == "public"):
                self.warnings.append(
                    f"competitor '{comp.get('competitor')}' missing source_url for public source"
                )

    def _check_data_quality_flags(self) -> None:
        dq = self.data.get("data_quality", {})
        gaps = dq.get("gaps_requiring_manual_input", [])
        if gaps:
            self.warnings.append(f"{len(gaps)} data gap(s) require manual input: {gaps}")
        stale = dq.get("stale_fields", [])
        if stale:
            self.warnings.append(f"{len(stale)} stale field(s) detected: {stale}")
        conflicts = dq.get("conflicting_sources", [])
        if conflicts:
            self.warnings.append(f"{len(conflicts)} source conflict(s) need review: {conflicts}")
