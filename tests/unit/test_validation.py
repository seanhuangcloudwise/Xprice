"""Tests for validation module — regression, backtest, outlier, override."""

from __future__ import annotations

import numpy as np

from src.validation.regression import RegressionValidator
from src.validation.backtest import Backtester
from src.validation.outlier_detection import OutlierDetector
from src.validation.override_policy import OverridePolicy


class TestRegressionValidator:
    def test_no_historical_data(self, sample_market_context):
        proposal = {
            "segment_proposals": {
                "enterprise": {"recommended_price": 50000},
            }
        }
        validator = RegressionValidator()
        result = validator.validate(proposal, sample_market_context, historical_data=None)
        assert result["overall_verdict"] == "conditional_pass"
        assert "enterprise" in result["segment_results"]

    def test_with_historical_data(self, sample_market_context):
        np.random.seed(42)
        X = np.random.rand(50, 3)
        y = X @ np.array([10000, 20000, 15000]) + 5000 + np.random.randn(50) * 500

        proposal = {
            "segment_proposals": {
                "enterprise": {"recommended_price": float(y.mean())},
            }
        }
        historical = {"enterprise": {"X": X.tolist(), "y": y.tolist()}}
        validator = RegressionValidator()
        result = validator.validate(proposal, sample_market_context, historical_data=historical)
        assert result["overall_verdict"] in ("pass", "conditional_pass", "fail")
        metrics = result["segment_results"]["enterprise"]["metrics"]
        assert 0 <= metrics["r_squared"] <= 1


class TestBacktester:
    def test_basic_backtest(self):
        bt = Backtester()
        result = bt.run(
            proposed_price=100,
            historical_prices=[95, 100, 105, 110],
            historical_volumes=[1000, 1000, 1000, 1000],
            elasticity=1.0,
        )
        assert result["periods_tested"] == 4
        assert 0 <= result["coverage_rate"] <= 1


class TestOutlierDetector:
    def test_not_outlier(self):
        det = OutlierDetector()
        result = det.detect(55, [40, 45, 50, 55, 60, 65, 70])
        assert not result["is_outlier"]

    def test_outlier(self):
        det = OutlierDetector()
        result = det.detect(200, [40, 45, 50, 55, 60, 65, 70])
        assert result["is_outlier"]

    def test_insufficient_data(self):
        det = OutlierDetector()
        result = det.detect(50, [40, 50])
        assert not result["is_outlier"]
        assert result["reason"] == "insufficient_data"


class TestOverridePolicy:
    def test_apply_override(self):
        report = {"overall_verdict": "fail"}
        result = OverridePolicy.apply_override(
            report,
            reason="Business urgency — new product launch",
            approved_by="VP Sales",
            override_expiry="2026-06-30",
            review_date="2026-05-15",
        )
        assert result["overall_verdict"] == "override_approved"
        assert result["high_risk"] is True
        assert result["override"]["approved_by"] == "VP Sales"

    def test_empty_reason_raises(self):
        import pytest
        with pytest.raises(ValueError, match="non-empty"):
            OverridePolicy.apply_override(
                {"overall_verdict": "fail"},
                reason="  ",
                approved_by="test",
                override_expiry="2026-06-30",
                review_date="2026-05-15",
            )
