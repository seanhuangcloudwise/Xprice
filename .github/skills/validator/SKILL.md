# Validator Skill — Statistical Regression & Backtesting

This skill verifies pricing proposals against historical data and statistical models to ensure they are defensible.

## When to Use

- Running regression analysis on proposed prices vs. historical data
- Performing backtests to evaluate price proposal robustness
- Detecting outliers in pricing proposals
- Interpreting validation metrics and making pass/fail decisions
- Processing human overrides on failed validation

## Input

- `data/artifacts/price-proposal.json`
- `data/artifacts/market-context.json`
- Historical pricing data in `data/reference/`

## Output

- `data/artifacts/regression-report.json` — validated against `schemas/regression-report.schema.json`.

## Workflow

1. **Data preparation** — Align historical prices with market factors (costs, demand, competition).
2. **Model fitting** — Linear regression + tree ensemble for cross-validation.
3. **Metric computation** — R², MAPE, residual distribution, confidence intervals.
4. **Backtesting** — Apply proposed prices to historical periods; measure predicted vs. actual outcomes.
5. **Sensitivity sweep** — Vary key inputs ±10%, ±20% and measure price impact.
6. **Outlier detection** — IQR method + isolation forest on residuals.
7. **Verdict** — `pass` / `fail` / `conditional_pass` based on threshold matrix.

## Default Thresholds

| Metric | Pass | Conditional | Fail |
|--------|------|-------------|------|
| R² | ≥ 0.80 | 0.70–0.80 | < 0.70 |
| MAPE | ≤ 10% | 10–15% | > 15% |
| Within 95% CI | Yes | Borderline (within 105% of bound) | No |
| Sensitivity | Elasticity 0.8–1.5 | 0.5–0.8 or 1.5–2.0 | < 0.5 or > 2.0 |

## Override Protocol

When a human overrides a `fail` verdict:
- `override_reason`: free-text business justification (required)
- `approved_by`: approver identity (required)
- `override_expiry`: ISO 8601 date; after this the override lapses (required)
- `review_date`: scheduled re-evaluation date (required)
- Downstream skills receive `high_risk: true` flag

## Conditional Pass

A `conditional_pass` means:
- Metrics are borderline; proceed with caution.
- The reviewer skill is informed of specific weak metrics.
- The synthesizer must acknowledge these in the final recommendation.

## Implementation

Use modules in `src/validation/`:
- `regression.py` — model fitting and R²/MAPE computation
- `backtest.py` — historical period simulation
- `outlier_detection.py` — IQR and isolation forest
- `override_policy.py` — human override recording and expiry management

## Rules

- Use deterministic statistical methods from `src/validation/`. Do NOT use LLM to generate statistical numbers.
- When validation fails, clearly state WHICH metrics failed and by how much.
- Overridden proposals carry a `high_risk` flag into downstream skills.
