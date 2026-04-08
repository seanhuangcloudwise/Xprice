"""Tests for review module — challenge schema, consensus, prompting."""

from __future__ import annotations

from src.review.challenge_schema import validate_challenge, filter_hallucinations
from src.review.consensus import compute_consensus
from src.review.review_prompting import build_review_prompt


class TestChallengeSchema:
    def test_valid_challenge(self):
        concern = {
            "topic": "Enterprise pricing too high",
            "severity": "high",
            "evidence_ref": "$.segment_proposals.enterprise.recommended_price",
            "impact_estimate": "12% potential revenue loss",
            "alternative_suggestion": "Reduce to 48000",
        }
        result = validate_challenge(concern)
        assert result["status"] == "valid_challenge"

    def test_missing_evidence(self):
        concern = {"topic": "Too high", "severity": "medium"}
        result = validate_challenge(concern)
        assert result["status"] == "hallucination_filtered"

    def test_missing_alternative(self):
        concern = {
            "topic": "Too high",
            "severity": "medium",
            "evidence_ref": "$.segment_proposals.enterprise",
        }
        result = validate_challenge(concern)
        assert result["status"] == "observation"


class TestFilterHallucinations:
    def test_filters_invalid_refs(self):
        concerns = [
            {"topic": "A", "severity": "high", "evidence_ref": "$.segment_proposals.enterprise", "alternative_suggestion": "X"},
            {"topic": "B", "severity": "high", "evidence_ref": "$.nonexistent.field", "alternative_suggestion": "Y"},
        ]
        valid_paths = {"segment_proposals.enterprise"}
        filtered, count = filter_hallucinations(concerns, valid_paths)
        assert len(filtered) == 1
        assert count == 1
        assert filtered[0]["topic"] == "A"


class TestConsensus:
    def test_basic_consensus(self):
        reviews = [
            {"model": "model-a", "stance": "challenge", "concerns": [
                {"topic": "price_too_high", "severity": "high"},
                {"topic": "weak_evidence", "severity": "medium"},
            ]},
            {"model": "model-b", "stance": "challenge", "concerns": [
                {"topic": "price_too_high", "severity": "high"},
            ]},
            {"model": "model-c", "stance": "accept", "concerns": []},
        ]
        result = compute_consensus(reviews)
        topics = {t["topic"]: t for t in result["conflict_topics"]}
        assert "price_too_high" in topics
        assert topics["price_too_high"]["consensus_score"] >= 0.6
        assert topics["price_too_high"]["requires_escalation"]

    def test_no_reviews(self):
        result = compute_consensus([])
        assert result["overall_consensus_score"] == 0


class TestPromptBuilder:
    def test_builds_prompt(self):
        prompt = build_review_prompt(
            {"product": "Test", "segment_proposals": {}},
            {"overall_verdict": "pass"},
        )
        assert "PRICE PROPOSAL" in prompt
        assert "REGRESSION VALIDATION" in prompt
        assert "stance" in prompt
