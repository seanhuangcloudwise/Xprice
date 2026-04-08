"""LLM Gateway — unified adapter for dispatching prompts to multiple LLM providers."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Protocol


class LLMClient(Protocol):
    """Protocol any LLM adapter must satisfy."""
    def complete(self, prompt: str, *, model: str, temperature: float) -> str: ...


class LLMGateway:
    """Dispatch the same prompt to multiple LLM backends and collect structured responses."""

    def __init__(self, clients: dict[str, LLMClient]) -> None:
        """*clients* maps model name → adapter instance."""
        self._clients = clients

    @property
    def model_names(self) -> list[str]:
        return list(self._clients.keys())

    def dispatch(
        self,
        prompt: str,
        *,
        models: list[str] | None = None,
        temperature: float = 0.3,
    ) -> list[dict[str, Any]]:
        """Send *prompt* to each model and return raw responses with metadata."""
        target_models = models or self.model_names
        results = []
        for model_name in target_models:
            client = self._clients.get(model_name)
            if client is None:
                continue
            raw = client.complete(prompt, model=model_name, temperature=temperature)
            results.append({
                "model": model_name,
                "raw_response": raw,
                "raw_response_hash": hashlib.sha256(raw.encode()).hexdigest(),
            })
        return results

    @staticmethod
    def parse_response(raw: str) -> dict[str, Any]:
        """Best-effort parse a model's text response into a structured challenge dict.

        Expected format: JSON with keys "stance" and "concerns".
        Falls back to a minimal structure if parsing fails.
        """
        try:
            # Try to extract JSON from the response
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(raw[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return {
            "stance": "abstain",
            "concerns": [],
            "_parse_error": "Could not extract structured JSON from response.",
        }
