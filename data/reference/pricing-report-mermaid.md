# Pricing Report Mermaid Appendix

## cost-plus
```mermaid
flowchart TD
A[输入 total_unit_cost]
B[输入 benchmark_margin]
A --> C[计算 cost_plus_price]
B --> C
C --> D[输出 cost_plus_price]
```

## value-based
```mermaid
flowchart TD
A[输入 segment_wtp]
B[输入 adoption_discount]
A --> C[计算 value_based_price]
B --> C
C --> D[输出 value_based_price]
```

## competitive
```mermaid
flowchart TD
A[输入 competitor_prices]
B[输入 position]
A --> C[计算 competitor_median]
B --> D[计算 position_offset]
C --> E[输出 competitive_price]
D --> E
```

## penetration
```mermaid
flowchart TD
A[输入 total_unit_cost]
B[输入 min_margin]
C[输入 lowest_competitor]
A --> D[计算 cost_floor]
B --> D
C --> E[计算 target_price]
D --> F[决策 final_price]
E --> F
F --> G[输出 penetration_price]
```

## dynamic
```mermaid
flowchart TD
A[输入 base_price]
B[输入 trend_direction]
C[输入 elasticity_estimate]
A --> D[计算 dynamic_multiplier]
B --> D
C --> D
D --> E[输出 dynamic_price]
```
