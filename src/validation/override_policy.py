"""Override policy — manage human force-approval of failed validations."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class OverridePolicy:
    """Record and check override decisions on failed validations."""

    @staticmethod
    def apply_override(
        report: dict[str, Any],
        *,
        reason: str,
        approved_by: str,
        override_expiry: str,
        review_date: str,
    ) -> dict[str, Any]:
        """Stamp an override on a regression report, flipping verdict to override_approved.

        Args:
            report: The regression-report dict (will be mutated).
            reason: Free-text business justification.
            approved_by: Approver identity.
            override_expiry: ISO date after which the override lapses.
            review_date: ISO date for scheduled re-evaluation.
        """
        if not reason.strip():
            raise ValueError("override_reason must be non-empty")

        report["overall_verdict"] = "override_approved"
        report["high_risk"] = True
        report["override"] = {
            "override_reason": reason,
            "approved_by": approved_by,
            "approved_at": datetime.now(timezone.utc).isoformat(),
            "override_expiry": override_expiry,
            "review_date": review_date,
        }
        return report

    @staticmethod
    def is_override_expired(override: dict[str, Any]) -> bool:
        """Check whether an existing override has expired."""
        expiry_str = override.get("override_expiry", "")
        if not expiry_str:
            return True
        expiry = datetime.fromisoformat(expiry_str)
        return datetime.now(timezone.utc).date() > expiry.date() if expiry.tzinfo else datetime.now(timezone.utc).date() > expiry.date()
