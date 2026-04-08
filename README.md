# XPrice — Multi-Agent Product Pricing Copilot

A five-agent closed-loop system for product pricing: data collection → pricing strategy → regression validation → multi-LLM challenge → synthesis & recommendation.

## Architecture

```
Collector → market-context.json
    ↓
Strategist → price-proposal.json
    ↓
Validator → regression-report.json
    ↓
Reviewer → llm-challenges.json
    ↓
Synthesizer → final-recommendation.json
```

## Agents

| Agent | Role | Input Artifact | Output Artifact |
|-------|------|---------------|----------------|
| Collector | Public data collection, cleaning, evidence tagging | raw data / manual input | market-context.json |
| Strategist | 5 methodology pricing engine | market-context.json | price-proposal.json |
| Validator | Regression, backtest, outlier detection | price-proposal.json | regression-report.json |
| Reviewer | Multi-LLM cross-review & challenge | price-proposal.json + regression-report.json | llm-challenges.json |
| Synthesizer | Conflict resolution & final recommendation | all upstream artifacts | final-recommendation.json |

## Pricing Methodologies

1. **Cost-Plus** — margin on top of unit costs
2. **Value-Based** — willingness-to-pay and ROI-driven
3. **Competitive** — benchmark against competitor pricing
4. **Penetration** — low-entry pricing for market share
5. **Dynamic** — demand/seasonality/elasticity-driven adjustment

## Quick Start

```bash
pip install -e ".[dev]"
pytest
```

## Documentation

- `docs/pricing-input-spec.md` - Input field specification and mapping
- `docs/practical-usage-and-adaptation.md` - Practical usage guide and how to adapt XPrice to other product pricing scenarios

## Project Structure

```
src/
├── collector/      # Data ingestion, cleaning, evidence registry
├── domain/         # 5 pricing methodology engines + scoring
├── validation/     # Regression, backtest, outlier detection
├── review/         # Multi-LLM gateway, challenge, consensus
├── orchestration/  # State machine, artifact routing, retry
└── reporting/      # Final recommendation, audit log, summary
schemas/            # JSON Schema for all 5 artifacts
data/               # Raw data, reference, artifacts, overrides
tests/              # Unit, integration, fixtures
```
