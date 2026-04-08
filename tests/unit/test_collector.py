"""Tests for collector modules — normalizers, freshness, quality gate, evidence."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta

from src.collector.normalizers import normalize_currency, normalize_tax, normalize_time_granularity, map_competitor_sku
from src.collector.freshness import FreshnessChecker
from src.collector.quality_gate import QualityGate
from src.collector.evidence_registry import EvidenceRegistry
from src.shared.models import Evidence


class TestNormalizers:
    def test_currency_conversion(self):
        rates = {"USD": 1.0, "CNY": 7.2}
        assert normalize_currency(100, "USD", "CNY", rates) == 720.0
        assert normalize_currency(720, "CNY", "USD", rates) == 100.0
        assert normalize_currency(100, "USD", "USD", rates) == 100

    def test_tax_normalization(self):
        assert normalize_tax(113, includes_tax=True, tax_rate=0.13) == 100.0
        assert normalize_tax(100, includes_tax=False, tax_rate=0.13, target_pretax=False) == 113.0

    def test_time_granularity(self):
        assert normalize_time_granularity(1000, "monthly", "yearly") == 12000.0
        assert normalize_time_granularity(12000, "yearly", "monthly") == 1000.0

    def test_sku_mapping(self):
        mapping = {"pro suite": "enterprise", "lite": "basic"}
        assert map_competitor_sku("VendorA Pro Suite Plus", mapping) == "enterprise"
        assert map_competitor_sku("Unknown Product", mapping) == "Unknown Product"


class TestFreshness:
    def test_fresh_data(self):
        now = datetime(2026, 4, 4, tzinfo=timezone.utc)
        checker = FreshnessChecker(now=now)
        result = checker.check("competitor_price", now - timedelta(days=5))
        assert not result["is_stale"]
        assert result["age_days"] == 5

    def test_stale_data(self):
        now = datetime(2026, 4, 4, tzinfo=timezone.utc)
        checker = FreshnessChecker(now=now)
        result = checker.check("competitor_price", now - timedelta(days=30))
        assert result["is_stale"]


class TestQualityGate:
    def test_pass(self, sample_market_context):
        gate = QualityGate(sample_market_context)
        result = gate.run_all()
        assert result["passed"]
        assert len(result["errors"]) == 0

    def test_missing_fields(self):
        gate = QualityGate({"currency": "CNY"})
        result = gate.run_all()
        assert not result["passed"]
        assert any("Missing required" in e for e in result["errors"])


class TestEvidenceRegistry:
    def test_register_and_get(self):
        registry = EvidenceRegistry()
        ev = Evidence(source_type="public", collected_at=datetime.now(timezone.utc), confidence=0.9)
        registry.register("competitor_price", ev)
        records = registry.get("competitor_price")
        assert len(records) == 1
        assert records[0]["confidence"] == 0.9

    def test_missing_evidence(self):
        registry = EvidenceRegistry()
        missing = registry.list_missing_evidence(["a", "b"])
        assert missing == ["a", "b"]

    def test_conflicts(self):
        registry = EvidenceRegistry()
        now = datetime.now(timezone.utc)
        registry.register("metric_x", Evidence(source_type="public", collected_at=now))
        registry.register("metric_x", Evidence(source_type="manual", collected_at=now))
        conflicts = registry.list_conflicts()
        assert len(conflicts) == 1
        assert "metric_x" == conflicts[0]["metric_id"]
