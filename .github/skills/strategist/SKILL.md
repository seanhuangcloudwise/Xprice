# Strategist Skill — Pricing Strategy Engine

This skill applies 5 pricing methodologies to market-context data and generates candidate price bands with traceable calculation chains.

## When to Use

- Selecting which pricing methodology applies to a given product/market
- Calculating candidate prices using any of the 5 methods
- Scoring and weighting multi-method proposals
- Explaining trade-offs between methodologies
- Generating alternative pricing scenarios

## Input

- `data/artifacts/market-context.json`

## Output

- `data/artifacts/price-proposal.json` — validated against `schemas/price-proposal.schema.json`.

## Workflow

1. **Methodology selection** — Evaluate which of the 5 methods apply given data availability and market conditions.
2. **Candidate price generation** — Run each applicable method; produce a price band (conservative / baseline / aggressive) per segment.
3. **Hybrid scoring** — Combine methods using weighted multi-objective scoring.
4. **Assumption documentation** — Trace every price back to formulas, input data refs, and stated assumptions.
5. **Risk flagging** — Auto-flag prices below cost floor, far outside competitive band, or dependent on low-confidence data.
6. **Alternative scenarios** — Always produce at least one alternative alongside the primary recommendation.

## Methodologies

### 1. Cost-Plus Pricing
- **Formula**: `unit_cost × (1 + target_margin)`
- **When**: Stable cost structure, commodity markets, regulatory environments requiring cost justification
- **Inputs**: unit costs (materials, labor, overhead, delivery, support), target margin %, industry margin benchmarks
- **Risks**: Ignores demand and competitive dynamics

### 2. Value-Based Pricing
- **Formula**: `customer_WTP × adoption_discount_factor`
- **When**: Differentiated products, quantifiable ROI, enterprise sales with business-case buyers
- **Inputs**: willingness-to-pay surveys/proxies, alternative solution costs, measurable value drivers, ROI payback period
- **Risks**: WTP estimates can be unreliable; requires strong value narrative

### 3. Competitive Pricing
- **Formula**: `competitor_band_position × strategic_offset`
- **When**: Crowded markets, price-sensitive segments, products with close substitutes
- **Inputs**: competitor list prices, discount patterns, feature parity scores, market share data
- **Risks**: Race to bottom; ignores your unique value

### 4. Penetration Pricing
- **Formula**: `cost_floor + minimal_margin` (or below cost within budget window)
- **When**: New market entry, land-and-expand strategy, winner-take-most dynamics
- **Inputs**: target market share, affordable loss window, channel expansion costs, competitor retaliation probability
- **Risks**: Difficult to raise prices later; may trigger competitive response

### 5. Dynamic Pricing
- **Formula**: `base_price × demand_multiplier × seasonality_factor × inventory_factor`
- **When**: Perishable inventory, high demand volatility, real-time pricing capability
- **Inputs**: demand signals, seasonal patterns, capacity/inventory levels, price elasticity estimates, event calendar
- **Risks**: Customer trust erosion; implementation complexity

## Multi-Method Scoring

The `scoring.py` engine evaluates each method on:
- **Profit** (0–100): Expected margin contribution
- **Competitiveness** (0–100): Position relative to market
- **Acceptability** (0–100): Customer perception and adoption likelihood
- **Risk** (0–100): Downside exposure and assumption sensitivity

Final recommendation = weighted combination based on strategic priority.

## Selection Matrix

| Method | Use When | Avoid When |
|--------|----------|------------|
| Cost-Plus | Stable costs, regulatory, commodity | High differentiation, volatile costs |
| Value-Based | Quantifiable ROI, enterprise buyers | Commodity, no differentiation data |
| Competitive | Crowded market, close substitutes | Unique product, no competitor data |
| Penetration | New entry, land-and-expand | Mature product, margin pressure |
| Dynamic | Volatile demand, perishable capacity | Trust-sensitive segments, low data |

## Implementation

Use modules in `src/domain/`:
- `cost_plus.py` — cost-plus calculation engine
- `value_based.py` — WTP and value driver analysis
- `competitive.py` — competitive band positioning
- `penetration.py` — market-entry pricing
- `dynamic_pricing.py` — demand/seasonality adjustment
- `scoring.py` — multi-method aggregation

## Rules

- NEVER invent prices from intuition. Every number must come from `src/domain/` calculation engines.
- If critical input data is missing or stale, note it in `data_gaps` and reduce the confidence score.
