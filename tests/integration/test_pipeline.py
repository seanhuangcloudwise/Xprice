"""Integration test — end-to-end artifact flow through all 5 stages."""

from __future__ import annotations

import json
from pathlib import Path

from src.shared.artifacts import ArtifactEnvelope, ArtifactWriter, ArtifactLoader
from src.domain import CostPlusPricing, ValueBasedPricing, CompetitivePricing
from src.domain.scoring import score_proposal, aggregate_methods
from src.validation.regression import RegressionValidator
from src.review.consensus import compute_consensus
from src.reporting.recommendation_builder import RecommendationBuilder
from src.orchestration.state_machine import PricingStateMachine, State
from src.orchestration.artifact_router import ArtifactRouter


def test_full_pipeline(sample_market_context, tmp_path):
    """Run the full pipeline: collect → strategize → validate → review → synthesize."""
    schemas_dir = Path("schemas")
    artifacts_dir = tmp_path / "artifacts"
    artifacts_dir.mkdir()

    writer = ArtifactWriter(base_dir=artifacts_dir, schemas_dir=schemas_dir)
    loader = ArtifactLoader(base_dir=artifacts_dir, schemas_dir=schemas_dir)
    sm = PricingStateMachine("integration-test")

    # --- Stage 1: Collect ---
    envelope = ArtifactEnvelope("market-context", "collector", sample_market_context)
    writer.write(envelope, filename="market-context.json")
    sm.transition(State.COLLECTED)

    ctx = loader.load("market-context.json")
    assert ctx["artifact_type"] == "market-context"

    # --- Stage 2: Strategize ---
    engines = [CostPlusPricing(), ValueBasedPricing(), CompetitivePricing()]
    segment_proposals = {}

    for seg in ctx["segments"]:
        seg_id = seg["segment_id"]
        method_results = {}
        for engine in engines:
            if engine.is_applicable(ctx):
                method_results[engine.method_name] = engine.calculate(seg_id, ctx)

        scores = score_proposal(seg_id, method_results, ctx)
        agg = aggregate_methods(method_results, scores)

        segment_proposals[seg_id] = {
            "recommended_price": agg["recommended_price"],
            "price_band": agg["price_band"],
            "methodology_results": method_results,
            "hybrid_score": {**scores, "weights": agg.get("weights_used", {})},
            "confidence": ctx["data_quality"]["overall_confidence"],
        }

    proposal_payload = {
        "product": ctx["product"]["name"],
        "currency": ctx["currency"],
        "methodologies_applied": [e.method_name for e in engines],
        "segment_proposals": segment_proposals,
        "assumptions": ["Standard cost structure", "Q2 2026 market conditions"],
        "risk_flags": [],
        "data_gaps": [],
    }
    envelope = ArtifactEnvelope("price-proposal", "strategist", proposal_payload)
    writer.write(envelope, filename="price-proposal.json")
    sm.transition(State.PROPOSED)

    proposal = loader.load("price-proposal.json")
    assert "enterprise" in proposal["segment_proposals"]

    # --- Stage 3: Validate ---
    validator = RegressionValidator()
    val_result = validator.validate(proposal, ctx, historical_data=None)
    val_payload = {
        "proposal_run_id": proposal["run_id"],
        **val_result,
        "high_risk": False,
        "backtest_summary": {"periods_tested": 0, "coverage_rate": 0, "avg_deviation": 0},
        "failed_metrics": val_result.get("failed_metrics", []),
    }
    envelope = ArtifactEnvelope("regression-report", "validator", val_payload)
    writer.write(envelope, filename="regression-report.json")
    sm.transition(State.VALIDATED)

    # --- Stage 4: Review (simulated) ---
    simulated_reviews = [
        {"model": "claude-sonnet", "stance": "accept", "concerns": [], "raw_response_hash": "aaa"},
        {"model": "gpt-4", "stance": "accept", "concerns": [], "raw_response_hash": "bbb"},
    ]
    consensus = compute_consensus(simulated_reviews)
    challenge_payload = {
        "proposal_run_id": proposal["run_id"],
        "models_used": ["claude-sonnet", "gpt-4"],
        "reviews": simulated_reviews,
        "conflict_summary": consensus,
        "hallucinations_filtered": 0,
    }
    envelope = ArtifactEnvelope("llm-challenges", "reviewer", challenge_payload)
    writer.write(envelope, filename="llm-challenges.json")
    sm.transition(State.CHALLENGED)

    # --- Stage 5: Synthesize ---
    challenges = loader.load("llm-challenges.json")
    validation = loader.load("regression-report.json")
    builder = RecommendationBuilder()
    rec_payload = builder.build(proposal, validation, challenges, ctx)
    rec_payload["approval"] = {"status": "pending"}
    envelope = ArtifactEnvelope("final-recommendation", "synthesizer", rec_payload)
    writer.write(envelope, filename="final-recommendation.json")
    sm.transition(State.FINALIZED)

    # Verify final state
    assert sm.state == State.FINALIZED
    router = ArtifactRouter(artifacts_dir)
    assert router.next_stage() == "complete"

    final = loader.load("final-recommendation.json")
    assert "enterprise" in final["segment_recommendations"]
    assert final["approval"]["status"] == "pending"
