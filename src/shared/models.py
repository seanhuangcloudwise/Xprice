"""Shared Pydantic models used across multiple modules."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Evidence(BaseModel):
    """Provenance metadata attached to every data point."""
    source_type: Literal["public", "manual"]
    source_url: str = ""
    source_channel: str = ""
    collected_at: datetime
    valid_from: str = ""
    valid_to: str = ""
    confidence: float = Field(ge=0, le=1, default=0.5)
    notes: str = ""


class PriceBand(BaseModel):
    """Conservative / baseline / aggressive price range for a segment."""
    floor: float = Field(ge=0)
    baseline: float = Field(ge=0)
    ceiling: float = Field(ge=0)


class MethodologyResult(BaseModel):
    """Output of a single pricing methodology for one segment."""
    calculated_price: float = Field(ge=0)
    formula: str
    inputs_used: dict
    rationale: str = ""


class HybridScore(BaseModel):
    """Multi-objective score for a segment proposal."""
    profit: float = Field(ge=0, le=100)
    competitiveness: float = Field(ge=0, le=100)
    acceptability: float = Field(ge=0, le=100)
    risk: float = Field(ge=0, le=100)
    weights: dict[str, float] = {}


class SegmentProposal(BaseModel):
    """Price proposal for a single market segment."""
    recommended_price: float = Field(ge=0)
    price_band: PriceBand
    methodology_results: dict[str, MethodologyResult]
    hybrid_score: HybridScore | None = None
    confidence: float = Field(ge=0, le=1, default=0.5)


class ValidationMetrics(BaseModel):
    """Statistical metrics for a single segment validation."""
    r_squared: float = Field(ge=0, le=1)
    mape: float = Field(ge=0)
    residual_std_error: float = Field(ge=0)
    confidence_interval_95: dict[str, float] = {}  # {"lower": ..., "upper": ...}
    within_confidence_interval: bool = True


class ValidationVerdict(BaseModel):
    """Verdict for a single segment."""
    proposed_price: float
    predicted_price: float = 0
    verdict: Literal["pass", "conditional_pass", "fail"] = "fail"
    metrics: ValidationMetrics | None = None
    sensitivity: dict[str, float] = {}
    outliers_detected: list[str] = []
