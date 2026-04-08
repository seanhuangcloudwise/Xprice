"""Collector module — data ingestion, normalization, evidence registration, and quality gating."""

from src.collector.normalizers import normalize_currency, normalize_tax, normalize_time_granularity
from src.collector.evidence_registry import EvidenceRegistry
from src.collector.freshness import FreshnessChecker
from src.collector.quality_gate import QualityGate

__all__ = [
    "normalize_currency", "normalize_tax", "normalize_time_granularity",
    "EvidenceRegistry", "FreshnessChecker", "QualityGate",
]
