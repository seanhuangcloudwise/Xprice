# Collector Skill — Market Data Collection

This skill handles gathering, cleaning, normalizing, and evidence-tagging market data needed by downstream pricing skills.

## When to Use

- Planning data collection for a new pricing exercise
- Evaluating data source reliability and freshness
- Normalizing heterogeneous data into the market-context schema
- Identifying data gaps that require manual supplementation
- Accepting user-provided manual data (costs, surveys, sales intelligence)

## Input

- User instructions specifying product, market segments, and competitors.
- Raw CSV/JSON files in `data/raw/`.
- Reference baselines in `data/reference/`.
- Manual overrides in `data/manual-overrides/`.

## Output

- `data/artifacts/market-context.json` — validated against `schemas/market-context.schema.json`.

## Workflow

1. **Scope** — Confirm product, segments, competitors, and geographies with the user.
2. **Collect** — Fetch public-channel data, accept manual uploads, organize by source tier.
3. **Normalize** — Unify currency, tax, time granularity, and product/SKU mapping.
4. **Evidence register** — Tag every data point with: `source_type`, `source_url`, `collected_at`, `valid_from`, `valid_to`, `confidence`, `notes`.
5. **Quality gate** — Reject data missing critical fields; flag stale data; quarantine outliers.
6. **Gap analysis** — List missing data in `gaps_requiring_manual_input`.

## Data Source Tiers

### Tier 1 — High Trust (use first)
- Government statistics bureaus, regulatory filings
- Public company financial reports (10-K, annual reports)
- Official product pricing pages
- Public procurement / tender result databases

### Tier 2 — Broad Coverage (cross-verify)
- Industry analyst reports (Gartner, IDC, Forrester summaries)
- App store / marketplace public pricing
- E-commerce platform listed prices
- Patent and technology databases (for value proxies)

### Tier 3 — Signal, Noisy (supplement only)
- Tech forums, Reddit, Hacker News discussions
- Social media sentiment and pricing mentions
- Channel partner anecdotal feedback

### Manual — Internal Sources
- Internal cost accounting sheets
- Customer interview transcripts
- Sales win/loss analysis reports
- Strategic planning documents

## Quality Assessment

Every data point must be scored on:
- **Freshness**: days since collection; threshold varies by metric type
- **Source authority**: Tier 1 > Tier 2 > Tier 3 > Manual
- **Cross-validation**: confirmed by 2+ independent sources = high confidence
- **Completeness**: percentage of required fields populated

## Normalization Rules

1. Currency → convert to a single base currency using daily rates
2. Tax treatment → normalize to pre-tax or post-tax consistently
3. Time granularity → align to monthly or quarterly periods
4. Product mapping → map competitor SKUs to internal product taxonomy

## Implementation

Use modules in `src/collector/`:
- `connectors/web_connector.py` — public web data fetching
- `connectors/csv_connector.py` — structured file import
- `normalizers.py` — unit, currency, and schema normalization
- `evidence_registry.py` — source tagging and audit trail
- `quality_gate.py` — completeness and freshness checks
- `freshness.py` — staleness threshold management

## Rules

- NEVER fabricate data. If a data point cannot be sourced, mark it as `missing`.
- When public and manual data conflict on the same metric, keep BOTH and flag for human review.
- Data older than the configured freshness threshold must be marked `stale` and cannot drive final pricing.
