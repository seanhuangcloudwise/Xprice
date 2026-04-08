"""Shared test fixtures for XPrice tests."""

from __future__ import annotations

import pytest


@pytest.fixture
def sample_market_context() -> dict:
    """A minimal but complete market-context for testing."""
    return {
        "schema_version": "1.0.0",
        "artifact_type": "market-context",
        "run_id": "00000000-0000-4000-8000-000000000001",
        "created_at": "2026-04-04T10:00:00+00:00",
        "created_by": "collector",
        "product": {"name": "XWidget Pro", "category": "SaaS"},
        "currency": "CNY",
        "segments": [
            {
                "segment_id": "enterprise",
                "segment_name": "Enterprise",
                "market_size": 5000,
                "avg_willingness_to_pay": 80000,
                "price_sensitivity": "low",
                "source": {
                    "source_type": "public",
                    "source_url": "https://example.com/report",
                    "collected_at": "2026-04-01T00:00:00+00:00",
                    "confidence": 0.85,
                },
            },
            {
                "segment_id": "smb",
                "segment_name": "SMB",
                "market_size": 50000,
                "avg_willingness_to_pay": 12000,
                "price_sensitivity": "high",
                "source": {
                    "source_type": "public",
                    "source_url": "https://example.com/report2",
                    "collected_at": "2026-04-01T00:00:00+00:00",
                    "confidence": 0.75,
                },
            },
        ],
        "competitor_prices": [
            {"competitor": "VendorA", "product_name": "A-Pro", "price": 70000, "source": {"source_type": "public", "source_url": "https://vendor-a.com/pricing", "collected_at": "2026-04-01T00:00:00+00:00", "confidence": 0.9}},
            {"competitor": "VendorB", "product_name": "B-Suite", "price": 55000, "source": {"source_type": "public", "source_url": "https://vendor-b.com/pricing", "collected_at": "2026-04-01T00:00:00+00:00", "confidence": 0.85}},
            {"competitor": "VendorC", "product_name": "C-Lite", "price": 40000, "source": {"source_type": "public", "source_url": "https://vendor-c.com/pricing", "collected_at": "2026-04-01T00:00:00+00:00", "confidence": 0.8}},
        ],
        "internal_costs": {
            "total_unit_cost": 15000,
            "material_cost": 5000,
            "labor_cost": 4000,
            "overhead_cost": 3000,
            "delivery_cost": 2000,
            "support_cost": 1000,
            "source": {"source_type": "manual", "collected_at": "2026-04-01T00:00:00+00:00", "confidence": 0.95},
        },
        "demand_signals": {
            "seasonality_pattern": "Q4_peak",
            "trend_direction": "growing",
            "elasticity_estimate": 0.8,
            "source": {"source_type": "public", "source_url": "https://example.com/trends", "collected_at": "2026-04-01T00:00:00+00:00", "confidence": 0.7},
        },
        "industry_benchmarks": {
            "avg_gross_margin": 0.65,
            "avg_net_margin": 0.20,
            "market_growth_rate": 0.12,
            "source": {"source_type": "public", "source_url": "https://example.com/benchmarks", "collected_at": "2026-04-01T00:00:00+00:00", "confidence": 0.8},
        },
        "data_quality": {
            "overall_confidence": 0.82,
            "stale_fields": [],
            "gaps_requiring_manual_input": [],
            "conflicting_sources": [],
        },
    }
