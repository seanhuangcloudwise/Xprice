# XPrice Agents

| Agent | File | Purpose |
|-------|------|---------|
| XPrice | `.github/agents/xprice.agent.md` | End-to-end pricing copilot with 5 skills: collector, strategist, validator, reviewer, synthesizer |

## Skills

| Skill | Stage | Skill File | Output Artifact |
|-------|-------|------------|-----------------|
| collector | 1. Data Collection | `.github/skills/collector/SKILL.md` | `market-context.json` |
| strategist | 2. Pricing Strategy | `.github/skills/strategist/SKILL.md` | `price-proposal.json` |
| validator | 3. Statistical Validation | `.github/skills/validator/SKILL.md` | `regression-report.json` |
| reviewer | 4. Multi-LLM Cross-Review | `.github/skills/reviewer/SKILL.md` | `llm-challenges.json` |
| synthesizer | 5. Final Synthesis | `.github/skills/synthesizer/SKILL.md` | `final-recommendation.json` |

## Workflow

```
@xprice collector  →  market-context.json
@xprice strategist →  price-proposal.json
@xprice validator  →  regression-report.json
@xprice reviewer   →  llm-challenges.json
@xprice synthesizer → final-recommendation.json
```

## Invocation

Use `@xprice` in Copilot Chat to invoke the pricing copilot. Specify a skill name to run a single stage, or request a full pipeline run.
