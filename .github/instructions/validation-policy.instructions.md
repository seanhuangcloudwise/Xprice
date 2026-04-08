---
applyTo: "src/validation/**"
---

# Validation Policy Instructions

## Pass/Fail Thresholds

- R² ≥ 0.70 required for `pass`; 0.60–0.70 = `conditional_pass`; < 0.60 = `fail`.
- MAPE ≤ 15% required for `pass`; 15–20% = `conditional_pass`; > 20% = `fail`.
- Proposed price must fall within 95% confidence interval for `pass`.
- Sensitivity elasticity 0.5–2.0 acceptable; outside = `fail`.

## Override Protocol

When a human overrides a `fail`:
1. `override_reason` — free text, must be non-empty.
2. `approved_by` — identity of the approver.
3. `override_expiry` — ISO 8601 date; after this the override lapses.
4. `review_date` — when to re-evaluate.
5. The artifact carries `high_risk: true` downstream.

## Conditional Pass

A `conditional_pass` means:
- Metrics are borderline; proceed with caution.
- The Reviewer agent is informed of specific weak metrics.
- The Synthesizer must acknowledge these in the final recommendation.
