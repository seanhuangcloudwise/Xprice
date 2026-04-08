# Reviewer Skill — Multi-LLM Cross-Review & Challenge

This skill orchestrates cross-model challenge sessions on pricing proposals to surface blind spots and strengthen recommendations.

## When to Use

- Dispatching pricing proposals for cross-model review
- Structuring challenge prompts for multiple LLMs
- Aggregating and scoring inter-model disagreements
- Filtering hallucinated or unsupported challenges

## Input

- `data/artifacts/price-proposal.json`
- `data/artifacts/regression-report.json`

## Output

- `data/artifacts/llm-challenges.json` — validated against `schemas/llm-challenges.schema.json`.

## Review Protocol

### Step 1: Prompt Construction
Build a standardized review prompt containing:
- The full `price-proposal.json` (methodology trace, assumptions, risks)
- The `regression-report.json` summary (pass/fail, key metrics)
- Explicit instruction: "You must cite specific fields from the input. Challenges without evidence are invalid."

### Step 2: Multi-Model Dispatch
Send the same prompt to N models (minimum 2, recommended 3). Each model responds with:
```json
{
  "stance": "accept | challenge | abstain",
  "concerns": [
    {
      "topic": "string",
      "severity": "low | medium | high | critical",
      "evidence_ref": "field path in input artifact",
      "impact_estimate": "quantified effect on price",
      "alternative_suggestion": "concrete alternative"
    }
  ]
}
```

### Step 3: Anti-Hallucination Gate
- Verify every `evidence_ref` actually exists in the input artifacts.
- Challenges with invalid references → discarded, logged as `hallucination_filtered`.
- Challenges without `alternative_suggestion` → downgraded to "observation".

### Step 4: Consensus Scoring
- Group challenges by `topic`.
- `consensus_score` = proportion of models raising the same concern.
- Score ≥ 0.6 with severity ≥ "high" → mandatory re-evaluation flag.

### Step 5: Escalation
- High-consensus, high-severity issues → routed back to strategist or validator.
- Low-consensus or low-severity → informational only, attached to final report.

## Scope Boundaries

Multi-LLM review applies ONLY to the **price-proposal** artifact. It does NOT review:
- Data collection methodology
- Statistical validation approach
- Final synthesis logic

## Challenge Quality Requirements

Every challenge MUST include:
1. `topic` — specific area of concern
2. `severity` — low / medium / high / critical
3. `evidence_ref` — JSON path in the input artifact (e.g., `$.candidate_prices.enterprise.cost_plus`)
4. `impact_estimate` — quantified effect (e.g., "potential 12% margin shortfall")
5. `alternative_suggestion` — concrete alternative (if missing → downgraded to "observation")

## Consensus Rules

- `consensus_score` = number of models raising the same topic / total models
- Score ≥ 0.6 AND severity ≥ "high" → mandatory escalation
- Score < 0.4 OR severity = "low" → informational only

## Implementation

Use modules in `src/review/`:
- `llm_gateway.py` — multi-provider dispatch
- `review_prompting.py` — standardized prompt construction
- `challenge_schema.py` — structured challenge format
- `consensus.py` — topic grouping and scoring

## Rules

- Challenges without an alternative suggestion are downgraded to "observation" — they inform but do not block.
- Challenges without evidence references from input artifacts are discarded with a note.
- Record each model's full response for audit purposes.
