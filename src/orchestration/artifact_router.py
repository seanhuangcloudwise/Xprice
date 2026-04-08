"""Artifact router — resolve which artifacts exist and push the workflow forward."""

from __future__ import annotations

from pathlib import Path
from typing import Any

ARTIFACT_NAMES = [
    "market-context.json",
    "price-proposal.json",
    "regression-report.json",
    "llm-challenges.json",
    "final-recommendation.json",
]


class ArtifactRouter:
    """Check artifact availability and determine the next stage."""

    def __init__(self, artifacts_dir: Path) -> None:
        self.artifacts_dir = artifacts_dir

    def available_artifacts(self) -> dict[str, bool]:
        """Return which artifacts exist on disk."""
        return {name: (self.artifacts_dir / name).exists() for name in ARTIFACT_NAMES}

    def next_stage(self) -> str:
        """Determine which stage should run next based on artifact availability."""
        avail = self.available_artifacts()
        if not avail.get("market-context.json"):
            return "collect"
        if not avail.get("price-proposal.json"):
            return "strategize"
        if not avail.get("regression-report.json"):
            return "validate"
        if not avail.get("llm-challenges.json"):
            return "review"
        if not avail.get("final-recommendation.json"):
            return "synthesize"
        return "complete"

    def artifact_path(self, name: str) -> Path:
        return self.artifacts_dir / name
