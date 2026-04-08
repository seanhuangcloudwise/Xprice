---
applyTo: "src/**/*.py,schemas/**,data/**"
---

# Pricing Domain Instructions

## Terminology

- **Segment**: A distinct customer group (e.g., Enterprise, Mid-Market, SMB) with different price sensitivity.
- **Price band**: A range [floor, baseline, ceiling] representing conservative, recommended, and aggressive prices.
- **Methodology trace**: The full calculation chain from inputs to output price, including formulas and intermediate values.
- **Confidence score**: A 0–1 float representing data quality; ≥ 0.8 = high, 0.5–0.8 = medium, < 0.5 = low.
- **Evidence**: A verifiable reference (URL, file path, record ID) supporting a data point.

## Methodology Selection Criteria

| Method | Use When | Avoid When |
|--------|----------|------------|
| Cost-Plus | Stable costs, regulatory, commodity | High differentiation, volatile costs |
| Value-Based | Quantifiable ROI, enterprise buyers | Commodity, no differentiation data |
| Competitive | Crowded market, close substitutes | Unique product, no competitor data |
| Penetration | New entry, land-and-expand | Mature product, margin pressure |
| Dynamic | Volatile demand, perishable capacity | Trust-sensitive segments, low data |

## Numeric Conventions

- All prices in the artifact's declared `currency` (ISO 4217).
- Margins as decimals (0.30 = 30%), not percentages.
- Confidence as float 0–1.
- Timestamps in ISO 8601 UTC.
