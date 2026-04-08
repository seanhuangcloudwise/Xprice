"""Tests for orchestration — state machine, artifact router, run context."""

from __future__ import annotations

import pytest
from pathlib import Path

from src.orchestration.state_machine import PricingStateMachine, State
from src.orchestration.artifact_router import ArtifactRouter
from src.orchestration.run_context import RunContext


class TestStateMachine:
    def test_happy_path(self):
        sm = PricingStateMachine("test-run")
        sm.transition(State.COLLECTED, reason="data collected")
        sm.transition(State.PROPOSED, reason="strategy generated")
        sm.transition(State.VALIDATED, reason="regression passed")
        sm.transition(State.CHALLENGED, reason="review done")
        sm.transition(State.FINALIZED, reason="synthesized")
        assert sm.state == State.FINALIZED
        assert len(sm.history) == 5

    def test_rejection_and_retry(self):
        sm = PricingStateMachine("test-run")
        sm.transition(State.COLLECTED)
        sm.transition(State.PROPOSED)
        sm.transition(State.REJECTED, reason="MAPE too high")
        sm.transition(State.PROPOSED, reason="re-priced")
        assert sm.state == State.PROPOSED

    def test_override(self):
        sm = PricingStateMachine("test-run")
        sm.transition(State.COLLECTED)
        sm.transition(State.PROPOSED)
        sm.transition(State.REJECTED)
        sm.transition(State.OVERRIDE_APPROVED, reason="VP override")
        sm.transition(State.CHALLENGED)
        assert sm.state == State.CHALLENGED

    def test_illegal_transition(self):
        sm = PricingStateMachine("test-run")
        with pytest.raises(ValueError, match="Illegal transition"):
            sm.transition(State.FINALIZED)


class TestArtifactRouter:
    def test_next_stage_empty(self, tmp_path):
        router = ArtifactRouter(tmp_path)
        assert router.next_stage() == "collect"

    def test_next_stage_after_collect(self, tmp_path):
        (tmp_path / "market-context.json").write_text("{}")
        router = ArtifactRouter(tmp_path)
        assert router.next_stage() == "strategize"

    def test_complete(self, tmp_path):
        for name in ["market-context.json", "price-proposal.json", "regression-report.json", "llm-challenges.json", "final-recommendation.json"]:
            (tmp_path / name).write_text("{}")
        router = ArtifactRouter(tmp_path)
        assert router.next_stage() == "complete"


class TestRunContext:
    def test_creates_dirs(self, tmp_path):
        ctx = RunContext("TestProduct", data_dir=tmp_path)
        ctx.ensure_dirs()
        assert (tmp_path / "artifacts").is_dir()
        assert (tmp_path / "raw").is_dir()
        assert (tmp_path / "reference").is_dir()
        assert (tmp_path / "manual-overrides").is_dir()
