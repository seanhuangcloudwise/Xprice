"""Run context — shared context object for a single pricing run."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class RunContext:
    """Encapsulates immutable metadata for a single pricing run."""

    def __init__(
        self,
        product_name: str,
        currency: str = "CNY",
        *,
        run_id: str | None = None,
        data_dir: Path = Path("data"),
    ) -> None:
        self.run_id = run_id or str(uuid.uuid4())
        self.product_name = product_name
        self.currency = currency
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.data_dir = data_dir
        self.artifacts_dir = data_dir / "artifacts"
        self.raw_dir = data_dir / "raw"
        self.reference_dir = data_dir / "reference"
        self.overrides_dir = data_dir / "manual-overrides"

    def ensure_dirs(self) -> None:
        """Create all data directories if they don't exist."""
        for d in [self.artifacts_dir, self.raw_dir, self.reference_dir, self.overrides_dir]:
            d.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "product_name": self.product_name,
            "currency": self.currency,
            "started_at": self.started_at,
        }
