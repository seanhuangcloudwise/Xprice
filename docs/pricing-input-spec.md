# XPrice 定价输入规范

## 1. 适用范围
XPrice 采用 5 阶段产物流水线：Collector -> Strategist -> Validator -> Reviewer -> Synthesizer。

本文只聚焦内置 5 种定价方法论的输入要求，明确：
- 哪些输入由 Agent 自主采集
- 哪些输入需要用户手工输入
- 输入字段与现有 schema/domain 实现的对应关系

## 2. 方法论输入表

### 2.1 cost_plus
| 输入字段 | 含义 | 来源(Agent自主采集/用户手工输入) | 必填性(硬必填/建议/条件必填) | 对应来源 |
|---|---|---|---|---|
| internal_costs.total_unit_cost | 单位总成本，成本加成的基数 | 用户手工输入 | 硬必填 | schemas/market-context.schema.json, src/domain/cost_plus.py |
| industry_benchmarks.avg_gross_margin | 行业毛利率基准，用于替代默认毛利 | Agent自主采集 | 建议 | schemas/market-context.schema.json, src/domain/cost_plus.py |

### 2.2 value_based
| 输入字段 | 含义 | 来源(Agent自主采集/用户手工输入) | 必填性(硬必填/建议/条件必填) | 对应来源 |
|---|---|---|---|---|
| segments[].segment_id | 分群标识，用于按 segment 计算 | 用户手工输入 | 硬必填 | schemas/market-context.schema.json, src/domain/value_based.py |
| segments[].avg_willingness_to_pay | 分群支付意愿(WTP) | 用户手工输入 | 条件必填(启用 value_based 时) | schemas/market-context.schema.json, src/domain/value_based.py |
| strategy_inputs.adoption_discount | 采用摩擦折扣系数(0-1) | 用户手工输入 | 条件必填(启用 value_based 时) | src/domain/value_based.py |
| segments[].price_sensitivity | 价格敏感度分档 | 用户手工输入 | 建议 | schemas/market-context.schema.json |

### 2.3 competitive
| 输入字段 | 含义 | 来源(Agent自主采集/用户手工输入) | 必填性(硬必填/建议/条件必填) | 对应来源 |
|---|---|---|---|---|
| competitor_prices[].price | 竞品价格样本 | Agent自主采集 | 条件必填(启用 competitive 时) | schemas/market-context.schema.json, src/domain/competitive.py |
| competitor_prices[].competitor | 竞品名称 | Agent自主采集 | 条件必填(启用 competitive 时) | schemas/market-context.schema.json |
| competitor_prices[].product_name | 竞品型号/套餐名 | Agent自主采集 | 条件必填(启用 competitive 时) | schemas/market-context.schema.json |
| competitor_prices[].features_included | 可比功能范围 | Agent自主采集 | 建议 | schemas/market-context.schema.json |
| strategy_inputs.position | 策略定位(undercut/match/premium) | 用户手工输入 | 条件必填(启用 competitive 时) | src/domain/competitive.py |

### 2.4 penetration
| 输入字段 | 含义 | 来源(Agent自主采集/用户手工输入) | 必填性(硬必填/建议/条件必填) | 对应来源 |
|---|---|---|---|---|
| internal_costs.total_unit_cost | 成本底座，决定成本地板 | 用户手工输入 | 条件必填(启用 penetration 时) | schemas/market-context.schema.json, src/domain/penetration.py |
| competitor_prices[].price | 市场低价参考 | Agent自主采集 | 条件必填(启用 penetration 时) | schemas/market-context.schema.json, src/domain/penetration.py |
| strategy_inputs.min_margin | 最低利润保护系数(0-1) | 用户手工输入 | 条件必填(启用 penetration 时) | src/domain/penetration.py |

### 2.5 dynamic
| 输入字段 | 含义 | 来源(Agent自主采集/用户手工输入) | 必填性(硬必填/建议/条件必填) | 对应来源 |
|---|---|---|---|---|
| demand_signals.elasticity_estimate | 需求弹性估计 | Agent自主采集 | 条件必填(启用 dynamic 时) | schemas/market-context.schema.json, src/domain/dynamic_pricing.py |
| demand_signals.trend_direction | 需求趋势(growing/stable/declining) | Agent自主采集 | 建议 | schemas/market-context.schema.json, src/domain/dynamic_pricing.py |
| demand_signals.seasonality_pattern | 季节性模式描述 | Agent自主采集 | 建议 | schemas/market-context.schema.json, src/domain/dynamic_pricing.py |
| internal_costs.total_unit_cost | 动态调价基线所需成本输入 | 用户手工输入 | 条件必填(启用 dynamic 且需有效基线时) | schemas/market-context.schema.json, src/domain/dynamic_pricing.py |
| industry_benchmarks.avg_gross_margin | 动态基线的行业毛利参考 | Agent自主采集 | 建议 | schemas/market-context.schema.json, src/domain/dynamic_pricing.py |

## 3. 用户手工输入清单
必须提供(建议在首次运行前一次性补齐)：
- product.name
- product.category
- currency
- segments[].segment_id
- segments[].segment_name
- internal_costs.total_unit_cost
- data_quality.overall_confidence

建议提供(提升方法论有效性)：
- segments[].avg_willingness_to_pay
- segments[].price_sensitivity
- strategy_inputs.position
- strategy_inputs.adoption_discount
- strategy_inputs.min_margin
- internal_costs.material_cost/labor_cost/overhead_cost/delivery_cost/support_cost

## 4. Agent自主采集清单
- competitor_prices[]: competitor, product_name, price, pricing_model, features_included, discount_patterns
- demand_signals: elasticity_estimate, trend_direction, seasonality_pattern
- industry_benchmarks: avg_gross_margin, avg_net_margin, market_growth_rate

## 5. 与 Schema 对齐说明
market-context 必填顶层字段(required)：
- schema_version
- artifact_type
- run_id
- created_at
- created_by
- product
- currency
- segments
- internal_costs
- data_quality

关键枚举示例：
- segments[].price_sensitivity: low / medium / high
- demand_signals.trend_direction: growing / stable / declining

price-proposal 中 methods 枚举：
- methodologies_applied: cost_plus / value_based / competitive / penetration / dynamic

## 6. 填写建议与常见坑
- total_unit_cost 必须大于 0，否则 cost_plus 与 penetration 失效，dynamic 基线也会失真。
- competitor_prices 为空时，competitive 与 penetration 无法有效计算。
- avg_willingness_to_pay 缺失时，value_based 会返回不可用结果。
- strategy_inputs 虽不在 market-context schema 中，但被策略计算类直接使用，建议作为外部配置并在编排层注入。
- currency 需使用 ISO 4217 三位大写代码，例如 USD/CNY/EUR。
- 证据字段建议始终填写 source_type/source_url/collected_at/confidence，便于审计与复盘。

## 7. 更友好的用户填写方式
为降低业务同学填写门槛，建议采用两层输入：
- 第 1 层(必填最小集): 先填能跑通首轮定价的最小字段。
- 第 2 层(增强字段): 再补充 WTP、竞品功能、需求信号与证据质量。

推荐填写顺序：
1. 先复制 data/raw/manual-input.user-form.yaml。
2. 按注释只替换 "TODO" 与示例数字。
3. 填完后再回填证据信息(source_type/source_url/collected_at/confidence)。
4. 若暂时缺失字段，先记录到 data_quality.gaps_requiring_manual_input。

### 7.1 业务问题到字段映射(问卷式)
| 业务问题 | 填写字段 | 必填性 |
|---|---|---|
| 你要定价的产品是什么？ | product.name, product.category, product.description | 硬必填(name/category) |
| 本次定价用什么币种？ | currency | 硬必填 |
| 目标客户分哪些群？ | segments[].segment_id, segments[].segment_name | 硬必填 |
| 每个分群大概愿意付多少钱？ | segments[].avg_willingness_to_pay | 建议 |
| 每个分群对价格敏感吗？ | segments[].price_sensitivity | 建议 |
| 单位成本是多少？ | internal_costs.total_unit_cost | 硬必填 |
| 是否有成本拆分？ | internal_costs.material_cost/labor_cost/overhead_cost/delivery_cost/support_cost | 建议 |
| 你希望的竞争定位是？ | strategy_inputs.position | 条件必填 |
| 价值定价折扣系数是多少？ | strategy_inputs.adoption_discount | 条件必填 |
| 渗透定价最小利润保护是多少？ | strategy_inputs.min_margin | 条件必填 |
| 当前信息可靠度有多高？ | data_quality.overall_confidence | 硬必填 |

### 7.2 推荐模板
- 面向业务填写(问卷式): data/raw/manual-input.user-form.yaml
- 面向技术对齐(schema式): data/raw/manual-input.spec.example.yaml

一般流程是先填 user-form，再由 Agent 转换/补齐为 schema 完整对象。
