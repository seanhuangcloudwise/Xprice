"""Abstract base interfaces for the four core engines."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class PricingMethod(ABC):
    """Interface for a single pricing methodology calculator."""

    method_name: str = ""

    @abstractmethod
    def calculate(self, segment_id: str, market_context: dict[str, Any]) -> dict[str, Any]:
        """Return {"calculated_price": float, "formula": str, "inputs_used": dict, "rationale": str}."""
        ...

    @abstractmethod
    def is_applicable(self, market_context: dict[str, Any]) -> bool:
        """Check whether this method can run given the available data."""
        ...


class ValidationEngine(ABC):
    """Interface for the regression / backtest validation layer."""

    @abstractmethod
    def validate(
        self, proposal: dict[str, Any], market_context: dict[str, Any], historical_data: Any = None
    ) -> dict[str, Any]:
        """Return {"overall_verdict": str, "segment_results": dict, ...}."""
        ...


class ReviewEngine(ABC):
    """Interface for the multi-LLM review / challenge layer."""

    @abstractmethod
    def challenge(
        self, proposal: dict[str, Any], validation_report: dict[str, Any]
    ) -> dict[str, Any]:
        """Return {"reviews": list, "conflict_summary": dict, ...}."""
        ...


class SynthesisEngine(ABC):
    """Interface for the final recommendation synthesis."""

    @abstractmethod
    def synthesize(
        self,
        market_context: dict[str, Any],
        proposal: dict[str, Any],
        validation_report: dict[str, Any],
        challenges: dict[str, Any],
    ) -> dict[str, Any]:
        """Return {"segment_recommendations": dict, "decision_summary": dict, ...}."""
        ...
