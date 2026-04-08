"""Review prompt builder — construct a standardized challenge prompt for LLMs."""

from __future__ import annotations

import json
from typing import Any

REVIEW_SYSTEM = """You are an expert pricing reviewer. Your job is to challenge the pricing proposal below.

Rules:
1. You MUST cite specific fields from the input using JSON paths (e.g., $.segment_proposals.enterprise.recommended_price).
2. Every concern must include: topic, severity (low/medium/high/critical), evidence_ref, impact_estimate, and alternative_suggestion.
3. If you have no concerns, respond with stance: "accept" and an empty concerns list.
4. Do NOT invent data. Only reference data present in the input.

Respond with ONLY a JSON object in this format:
{
  "stance": "accept" | "challenge" | "abstain",
  "concerns": [
    {
      "topic": "...",
      "severity": "low|medium|high|critical",
      "evidence_ref": "$.path.to.field",
      "impact_estimate": "quantified effect ...",
      "alternative_suggestion": "concrete alternative ..."
    }
  ]
}"""


def build_review_prompt(
    proposal: dict[str, Any],
    validation_report: dict[str, Any],
) -> str:
    """Build the full prompt: system instructions + proposal summary + validation summary."""
    proposal_json = json.dumps(proposal, indent=2, ensure_ascii=False, default=str)
    validation_json = json.dumps(validation_report, indent=2, ensure_ascii=False, default=str)

    return f"""{REVIEW_SYSTEM}

--- PRICE PROPOSAL ---
{proposal_json}

--- REGRESSION VALIDATION REPORT ---
{validation_json}

Please review the above and respond with your structured JSON assessment."""
