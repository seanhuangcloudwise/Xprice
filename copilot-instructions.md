# XPrice Workspace Instructions

This workspace implements a product pricing copilot system. A single **XPrice** agent orchestrates 5 skills through structured JSON artifacts to produce auditable pricing recommendations.

## Domain Context

- **Product pricing** across multiple market segments (Enterprise, Mid-Market, SMB).
- Five pricing methodologies: Cost-Plus, Value-Based, Competitive, Penetration, Dynamic.
- All pricing numbers MUST originate from deterministic calculations in `src/domain/`, never from LLM inference.
- LLMs are used ONLY for reasoning, challenge, and review — never as the source of truth for final prices.

## Artifact-Driven Workflow

The XPrice agent uses 5 skills sequentially. Each skill reads upstream JSON artifacts and writes downstream ones:

```
collector   → market-context.json
strategist  → price-proposal.json
validator   → regression-report.json
reviewer    → llm-challenges.json
synthesizer → final-recommendation.json
```

All artifacts are validated against JSON Schemas in `schemas/` before being accepted.

## Key Rules

1. Every data point must carry `source_type`, `source_url`, `confidence`, and `collected_at`.
2. Validation failures default to rejection; human override requires documented reason, approver, and expiry.
3. Multi-LLM review applies ONLY to the pricing proposal stage.
4. Challenges without evidence or alternative suggestions are downgraded to "observation" status.
5. Raw data is immutable; artifacts are append-only; overrides are stored separately.
