"""Shared models, artifact I/O, and base interfaces used across all XPrice modules."""

from src.shared.artifacts import ArtifactEnvelope, ArtifactWriter, ArtifactLoader
from src.shared.models import Evidence, PriceBand, SegmentProposal, ValidationVerdict
from src.shared.interfaces import PricingMethod, ValidationEngine, ReviewEngine, SynthesisEngine

__all__ = [
    "ArtifactEnvelope", "ArtifactWriter", "ArtifactLoader",
    "Evidence", "PriceBand", "SegmentProposal", "ValidationVerdict",
    "PricingMethod", "ValidationEngine", "ReviewEngine", "SynthesisEngine",
]
