---
applyTo: "src/review/**"
---

# Review Policy Instructions

## Scope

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

## Anti-Hallucination

- Verify every `evidence_ref` path exists in the input artifact
- Invalid references → discarded, logged
- Models must NOT generate data points not present in the input
