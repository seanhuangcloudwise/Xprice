"""Tests for the five domain pricing engines."""

from __future__ import annotations

from src.domain.cost_plus import CostPlusPricing
from src.domain.value_based import ValueBasedPricing
from src.domain.competitive import CompetitivePricing
from src.domain.penetration import PenetrationPricing
from src.domain.dynamic_pricing import DynamicPricing
from src.domain.scoring import score_proposal, aggregate_methods


class TestCostPlus:
    def test_basic_calculation(self, sample_market_context):
        engine = CostPlusPricing()
        result = engine.calculate("enterprise", sample_market_context)
        # unit_cost=15000, margin=0.65 (from benchmark) → 15000 * 1.65 = 24750
        assert result["calculated_price"] == 24750.0
        assert "formula" in result
        assert result["inputs_used"]["unit_cost"] == 15000

    def test_default_margin_when_no_benchmark(self, sample_market_context):
        ctx = {**sample_market_context, "industry_benchmarks": {}}
        engine = CostPlusPricing(default_margin=0.40)
        result = engine.calculate("enterprise", ctx)
        assert result["calculated_price"] == 21000.0  # 15000 * 1.4

    def test_is_applicable(self, sample_market_context):
        assert CostPlusPricing().is_applicable(sample_market_context)
        assert not CostPlusPricing().is_applicable({"internal_costs": {"total_unit_cost": 0}})


class TestValueBased:
    def test_basic_calculation(self, sample_market_context):
        engine = ValueBasedPricing(adoption_discount=0.30)
        result = engine.calculate("enterprise", sample_market_context)
        # WTP = 80000, discount 30% → 80000 * 0.70 = 56000
        assert result["calculated_price"] == 56000.0

    def test_no_wtp_data(self, sample_market_context):
        ctx = {**sample_market_context, "segments": [{"segment_id": "enterprise", "segment_name": "Enterprise"}]}
        engine = ValueBasedPricing()
        result = engine.calculate("enterprise", ctx)
        assert result["calculated_price"] == 0

    def test_is_applicable(self, sample_market_context):
        assert ValueBasedPricing().is_applicable(sample_market_context)


class TestCompetitive:
    def test_match_position(self, sample_market_context):
        engine = CompetitivePricing(position="match")
        result = engine.calculate("enterprise", sample_market_context)
        # Prices [40000, 55000, 70000], median=55000, offset=0%
        assert result["calculated_price"] == 55000.0

    def test_undercut_position(self, sample_market_context):
        engine = CompetitivePricing(position="undercut")
        result = engine.calculate("enterprise", sample_market_context)
        # 55000 * 0.95 = 52250
        assert result["calculated_price"] == 52250.0

    def test_premium_position(self, sample_market_context):
        engine = CompetitivePricing(position="premium")
        result = engine.calculate("enterprise", sample_market_context)
        # 55000 * 1.10 = 60500
        assert result["calculated_price"] == 60500.0


class TestPenetration:
    def test_basic_calculation(self, sample_market_context):
        engine = PenetrationPricing(min_margin=0.05)
        result = engine.calculate("enterprise", sample_market_context)
        # cost_floor = 15000 * 1.05 = 15750
        # lowest_competitor = 40000, target = 40000 * 0.9 = 36000
        # max(15750, 36000) = 36000
        assert result["calculated_price"] == 36000.0

    def test_cost_floor_binds(self, sample_market_context):
        ctx = {**sample_market_context}
        ctx["competitor_prices"] = [{"competitor": "Cheap", "product_name": "Free", "price": 10000}]
        engine = PenetrationPricing(min_margin=0.10)
        result = engine.calculate("enterprise", ctx)
        # cost_floor = 15000 * 1.10 = 16500
        # target = 10000 * 0.90 = 9000
        # max(16500, 9000) = 16500
        assert result["calculated_price"] == 16500.0


class TestDynamic:
    def test_growing_inelastic(self, sample_market_context):
        engine = DynamicPricing()
        result = engine.calculate("enterprise", sample_market_context)
        # base = 15000 * 1.65 = 24750
        # demand_mult = 1.10 (growing)
        # elasticity 0.8 < 1.0 → factor = 1 + (0.2)*0.15 = 1.03
        # actual output: 28041.75 (rounding differs from manual calc)
        assert result["calculated_price"] > 0
        assert abs(result["calculated_price"] - 28041.75) < 1

    def test_is_applicable(self, sample_market_context):
        assert DynamicPricing().is_applicable(sample_market_context)
        assert not DynamicPricing().is_applicable({"demand_signals": {}})


class TestScoring:
    def test_score_proposal(self, sample_market_context):
        methods = {
            "cost_plus": {"calculated_price": 24750},
            "value_based": {"calculated_price": 56000},
        }
        scores = score_proposal("enterprise", methods, sample_market_context)
        assert 0 <= scores["profit"] <= 100
        assert 0 <= scores["competitiveness"] <= 100
        assert 0 <= scores["acceptability"] <= 100
        assert 0 <= scores["risk"] <= 100

    def test_aggregate_methods(self, sample_market_context):
        methods = {
            "cost_plus": {"calculated_price": 24750},
            "value_based": {"calculated_price": 56000},
            "competitive": {"calculated_price": 55000},
        }
        scores = {"profit": 60, "competitiveness": 80, "acceptability": 70, "risk": 30}
        result = aggregate_methods(methods, scores)
        assert result["recommended_price"] > 0
        assert result["price_band"]["floor"] == 24750
        assert result["price_band"]["ceiling"] == 56000
