"""Audit log — append-only record of every stage execution and human intervention."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class AuditLog:
    """Append-only audit logger writing JSONL entries."""

    def __init__(self, log_path: Path = Path("data/artifacts/audit.jsonl")) -> None:
        self.log_path = log_path

    def log(
        self,
        *,
        run_id: str,
        agent_id: str,
        action: str,
        input_hash: str = "",
        output_hash: str = "",
        model_id: str = "",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Append one audit entry."""
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "run_id": run_id,
            "agent_id": agent_id,
            "action": action,
            "input_hash": input_hash,
            "output_hash": output_hash,
            "model_id": model_id,
            "details": details or {},
        }
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_path, "a") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def read_all(self) -> list[dict[str, Any]]:
        """Read all audit entries."""
        if not self.log_path.exists():
            return []
        entries = []
        with open(self.log_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
        return entries
