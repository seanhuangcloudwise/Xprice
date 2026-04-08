---
applyTo: "schemas/**,src/orchestration/**,data/artifacts/**"
---

# Artifact Schema Instructions

## Core Artifacts

| Artifact | Producer | Consumer | Schema |
|----------|----------|----------|--------|
| market-context.json | Collector | Strategist, Validator | `schemas/market-context.schema.json` |
| price-proposal.json | Strategist | Validator, Reviewer, Synthesizer | `schemas/price-proposal.schema.json` |
| regression-report.json | Validator | Reviewer, Synthesizer | `schemas/regression-report.schema.json` |
| llm-challenges.json | Reviewer | Synthesizer | `schemas/llm-challenges.schema.json` |
| final-recommendation.json | Synthesizer | Human | `schemas/final-recommendation.schema.json` |

## Mandatory Envelope Fields (all artifacts)

Every artifact MUST include these top-level fields:
- `schema_version`: semver string (e.g. "1.0.0")
- `artifact_type`: one of the 5 artifact names
- `run_id`: unique run identifier (UUID)
- `created_at`: ISO 8601 timestamp
- `created_by`: agent identifier

## Validation Rules

1. All artifacts must pass JSON Schema validation before being written to `data/artifacts/`.
2. Numeric fields must be finite (no NaN, Infinity).
3. Arrays that should be non-empty are marked `minItems: 1` in the schema.
4. `source_url` fields must be valid URIs or explicit `"manual://..."` references.
