"""Artifact envelope, reader, and writer — the single I/O layer for all agent handoffs."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema

ARTIFACTS_DIR = Path("data/artifacts")
SCHEMAS_DIR = Path("schemas")


class ArtifactEnvelope:
    """Standard metadata wrapper applied to every artifact."""

    def __init__(
        self,
        artifact_type: str,
        created_by: str,
        payload: dict[str, Any],
        *,
        run_id: str | None = None,
        schema_version: str = "1.0.0",
    ) -> None:
        self.schema_version = schema_version
        self.artifact_type = artifact_type
        self.run_id = run_id or str(uuid.uuid4())
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.created_by = created_by
        self.payload = payload

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "artifact_type": self.artifact_type,
            "run_id": self.run_id,
            "created_at": self.created_at,
            "created_by": self.created_by,
            **self.payload,
        }


def _content_hash(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()


class ArtifactWriter:
    """Write a validated artifact to the artifacts directory."""

    def __init__(self, base_dir: Path = ARTIFACTS_DIR, schemas_dir: Path = SCHEMAS_DIR) -> None:
        self.base_dir = base_dir
        self.schemas_dir = schemas_dir

    def write(self, envelope: ArtifactEnvelope, *, filename: str | None = None) -> Path:
        data = envelope.to_dict()

        # Validate against schema
        schema_path = self.schemas_dir / f"{envelope.artifact_type}.schema.json"
        if schema_path.exists():
            with open(schema_path) as f:
                schema = json.load(f)
            jsonschema.validate(instance=data, schema=schema)

        self.base_dir.mkdir(parents=True, exist_ok=True)
        fname = filename or f"{envelope.artifact_type}.json"
        out_path = self.base_dir / fname

        data["_content_hash"] = _content_hash(data)
        with open(out_path, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return out_path


class ArtifactLoader:
    """Load and optionally validate an artifact from disk."""

    def __init__(self, base_dir: Path = ARTIFACTS_DIR, schemas_dir: Path = SCHEMAS_DIR) -> None:
        self.base_dir = base_dir
        self.schemas_dir = schemas_dir

    def load(self, filename: str, *, validate: bool = True) -> dict[str, Any]:
        path = self.base_dir / filename
        with open(path) as f:
            data = json.load(f)

        if validate:
            artifact_type = data.get("artifact_type", "")
            schema_path = self.schemas_dir / f"{artifact_type}.schema.json"
            if schema_path.exists():
                with open(schema_path) as f:
                    schema = json.load(f)
                jsonschema.validate(instance=data, schema=schema)

        return data
