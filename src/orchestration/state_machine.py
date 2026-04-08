"""Pricing workflow state machine."""

from __future__ import annotations

from enum import Enum
from typing import Any


class State(str, Enum):
    DRAFT = "draft"
    COLLECTED = "collected"
    PROPOSED = "proposed"
    VALIDATED = "validated"
    REJECTED = "rejected"
    OVERRIDE_APPROVED = "override_approved"
    CHALLENGED = "challenged"
    FINALIZED = "finalized"


# Valid transitions: {current_state: set_of_allowed_next_states}
TRANSITIONS: dict[State, set[State]] = {
    State.DRAFT: {State.COLLECTED},
    State.COLLECTED: {State.PROPOSED},
    State.PROPOSED: {State.VALIDATED, State.REJECTED},
    State.VALIDATED: {State.CHALLENGED},
    State.REJECTED: {State.PROPOSED, State.OVERRIDE_APPROVED},
    State.OVERRIDE_APPROVED: {State.CHALLENGED},
    State.CHALLENGED: {State.FINALIZED, State.PROPOSED},  # can loop back
    State.FINALIZED: set(),  # terminal
}


class PricingStateMachine:
    """Drive the pricing workflow through defined states."""

    def __init__(self, run_id: str) -> None:
        self.run_id = run_id
        self.state = State.DRAFT
        self.history: list[dict[str, Any]] = []

    def transition(self, target: State, *, reason: str = "") -> None:
        """Move to *target* state. Raises ValueError on illegal transition."""
        allowed = TRANSITIONS.get(self.state, set())
        if target not in allowed:
            raise ValueError(
                f"Illegal transition {self.state.value} → {target.value}. "
                f"Allowed: {[s.value for s in allowed]}"
            )
        prev = self.state
        self.state = target
        self.history.append({
            "from": prev.value,
            "to": target.value,
            "reason": reason,
        })

    def can_transition(self, target: State) -> bool:
        return target in TRANSITIONS.get(self.state, set())

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "current_state": self.state.value,
            "history": self.history,
        }
