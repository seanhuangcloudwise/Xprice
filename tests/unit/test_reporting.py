"""Tests for reporting — recommendation builder, audit log."""

from __future__ import annotations

from src.reporting.recommendation_builder import RecommendationBuilder
from src.reporting.audit_log import AuditLog
from src.reporting.summary_renderer import render_text_summary


class TestRecommendationBuilder:
    def test_build_basic(self):
        proposal = {
            "product": "XWidget",
            "currency": "CNY",
            "segment_proposals": {
                "enterprise": {
                    "recommended_price": 50000,
                    "price_band": {"floor": 40000, "baseline": 50000, "ceiling": 60000},
                    "methodology_results": {
                        "cost_plus": {"calculated_price": 24750},
                        "value_based": {"calculated_price": 56000},
                    },
                    "confidence": 0.8,
                },
            },
        }
        validation = {
            "overall_verdict": "pass",
            "segment_results": {
                "enterprise": {"proposed_price": 50000, "predicted_price": 48000, "verdict": "pass"},
            },
        }
        challenges = {
            "conflict_summary": {
                "conflict_topics": [],
                "overall_consensus_score": 0,
                "escalation_required": False,
            },
        }
        builder = RecommendationBuilder()
        result = builder.build(proposal, validation, challenges, {})
        assert "enterprise" in result["segment_recommendations"]
        assert result["segment_recommendations"]["enterprise"]["recommended_price"] == 50000
        assert result["approval"]["status"] == "pending"


class TestAuditLog:
    def test_log_and_read(self, tmp_path):
        log = AuditLog(log_path=tmp_path / "audit.jsonl")
        log.log(run_id="r1", agent_id="collector", action="collect", input_hash="abc")
        log.log(run_id="r1", agent_id="strategist", action="strategize", input_hash="def")
        entries = log.read_all()
        assert len(entries) == 2
        assert entries[0]["agent_id"] == "collector"


class TestSummaryRenderer:
    def test_render(self):
        rec = {
            "product": "TestProd",
            "currency": "CNY",
            "segment_recommendations": {
                "enterprise": {
                    "recommended_price": 50000,
                    "acceptable_range": {"floor": 40000, "ceiling": 60000},
                    "primary_methodology": "value_based",
                    "confidence": 0.8,
                    "risk_level": "low",
                    "was_modified": False,
                    "original_proposal_price": 50000,
                },
            },
            "decision_summary": {"challenges_addressed": [], "challenges_deferred": []},
            "monitoring_plan": {"review_cadence": "monthly", "rollback_conditions": ["win rate < 30%"]},
            "approval": {"status": "pending"},
        }
        text = render_text_summary(rec)
        assert "50000" in text
        assert "enterprise" in text
