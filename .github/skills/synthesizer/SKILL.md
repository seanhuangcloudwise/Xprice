# Synthesizer Skill — Conflict Resolution & Final Recommendation

This skill integrates all upstream artifacts into a final, auditable pricing recommendation.

## When to Use

- Producing the final pricing recommendation after all upstream stages complete
- Resolving conflicts between strategy, validation, and review findings
- Generating the approval workflow and monitoring plan
- Comparing original vs. corrected proposals

## Input

- `data/artifacts/price-proposal.json`
- `data/artifacts/regression-report.json`
- `data/artifacts/llm-challenges.json`
- `data/artifacts/market-context.json`

## Output

- `data/artifacts/final-recommendation.json` — validated against `schemas/final-recommendation.schema.json`.

## Workflow

1. **Conflict resolution** — Prioritize: hard constraints > validation verdicts > high-evidence challenges > strategy preferences.
2. **Proposal finalization** — Produce both the original proposal and a corrected version (if challenges warrant changes), with a clear diff.
3. **Decision documentation** — Every decision must cite which artifact, field, and evidence led to the conclusion.
4. **Monitoring plan** — Attach post-launch KPIs, monitoring thresholds, and rollback conditions.
5. **Approval workflow** — Record human approval chain: approver, timestamp, scope, expiry.

## Conflict Resolution Priority

1. Hard constraints (cost floors, regulatory limits)
2. Validation verdicts (statistical evidence)
3. High-consensus challenges (multi-LLM agreement ≥ 0.6)
4. Strategy preferences

## Implementation

Use modules in `src/reporting/`:
- `recommendation_builder.py` — final artifact assembly
- `audit_log.py` — decision audit trail
- `summary_renderer.py` — human-readable summary generation

## Rules

- NEVER finalize if there are unresolved high-severity challenges (severity ≥ "high" AND consensus_score ≥ 0.6).
- Any human intervention (override, manual approval) must be recorded with `approved_by`, `approved_at`, `reason`, and `expiry`.
- The final recommendation must include both the recommended price AND the acceptable range (floor–ceiling).
- Attach rollback conditions: what market signals would trigger a price revision.
