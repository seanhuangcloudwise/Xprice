# XPrice 定价报告 - 云智慧数据中心机器人 X1

生成日期：2026-04-07

产品名称：云智慧数据中心机器人 X1

目标币种：CNY

覆盖细分：target-customer

## 执行摘要

本报告按 data/reference/pricing-report.spec.md 生成，优先读取 data/artifacts 中生效数据并回退到原始采集与人工输入。
当前输出覆盖定价方法总表、人工输入总表、采集信息总表与方法流程图附录。
由于本轮尚无 price-proposal.json 与 final-recommendation.json，方法结果基于 market-context 直接计算，结论应与后续策略/验证产物联合复核。

---

## 1. 定价方法总表

| 方法 | 是否适用 | 定价结果 | 关键输入明细（来源文件 + 参数中文解释） | 计算讲解 | 主要风险/限制 |
| --- | --- | --- | --- | --- | --- |
| Cost-Plus | 是 | target-customer=253,508.33 CNY | 主要来源：data/artifacts/market-context.json::internal_costs.total_unit_cost；data/artifacts/market-context.json::industry_benchmarks.avg_gross_margin<br>target-customer: unit_cost=174833.33（单位产品总成本）；margin=0.45（目标毛利率（优先行业基准））；margin_source=industry_benchmark（毛利率来源（行业基准/默认）） | target-customer: 公式=unit_cost × (1 + margin)；输出=253,508.33 CNY；解释=Cost-plus at 45% margin on unit cost 174833.33. Margin sourced from industry benchmark. | 依赖当前数据质量；低可信采集数据会扩大偏差。 |
| Value-Based | 是 | target-customer=280,378.70 CNY | 主要来源：data/artifacts/market-context.json::segments[].avg_willingness_to_pay；data/raw/manual-input.user-form.yaml::strategy_inputs.adoption_discount<br>target-customer: wtp=400541（客群愿付价格（WTP））；adoption_discount=0.3（价值法折扣系数（市场导入折扣））；segment_id=target-customer（客群标识） | target-customer: 公式=WTP × (1 - adoption_discount)；输出=280,378.70 CNY；解释=Value-based: customer WTP 400541 discounted by 30% adoption friction to arrive at 280378.7. | 依赖当前数据质量；低可信采集数据会扩大偏差。 |
| Competitive | 是 | target-customer=300,000.00 CNY | 主要来源：data/artifacts/market-context.json::competitor_prices[].price；data/raw/manual-input.user-form.yaml::strategy_inputs.position<br>target-customer: competitor_count=5（有效竞品样本数）；competitor_low=250000（竞品最低价）；competitor_median=300000（竞品中位价）；competitor_high=400000（竞品最高价）；position=match（竞争定位策略（undercut/match/premium）） | target-customer: 公式=competitor_median × (1 + +0%)；输出=300,000.00 CNY；解释=Competitive match: median competitor price 300000, offset +0% → 300000.0. Range [250000–400000] across 5 competitors. | 依赖当前数据质量；低可信采集数据会扩大偏差。 |
| Penetration | 是 | target-customer=349,666.66 CNY | 主要来源：data/artifacts/market-context.json::internal_costs.total_unit_cost；data/raw/manual-input.user-form.yaml::strategy_inputs.min_margin；data/artifacts/market-context.json::competitor_prices[].price<br>target-customer: unit_cost=174833.33（单位产品总成本）；min_margin=1.0（最低利润保护系数）；cost_floor=349666.66（成本底价（成本+利润保护））；lowest_competitor=250000（最低竞品价）；target_before_floor=225000.0（渗透目标价（底价保护前）） | target-customer: 公式=max(cost_floor, lowest_competitor × 0.90)；输出=349,666.66 CNY；解释=Penetration: target 10% below lowest competitor (250000) = 225000.0, floored at cost + 100% margin = 349666.66. Final: 349666.66. | 依赖当前数据质量；低可信采集数据会扩大偏差。 |
| Dynamic | 否 | N/A | 主要来源：data/artifacts/market-context.json::demand_signals.*；data/artifacts/market-context.json::internal_costs.total_unit_cost | 输入不足，方法未触发。 | 缺少必要输入字段，标记为不适用。 |

## 2. 人工输入信息总表（完整参数，层次结构）

| 一级模块 | 二级分组 | 参数路径 | 参数中文名 | 当前值 | 单位/枚举 | 必填性 | 说明 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| schema_version | - | schema_version | schema_version | 1.0.0 | - | 建议 | 手工输入参数 |
| artifact_type | - | artifact_type | artifact_type | market-context | - | 建议 | 手工输入参数 |
| run_id | - | run_id | run_id | 未提供 | - | 建议 | 手工输入参数 |
| created_at | - | created_at | created_at | 未提供 | - | 建议 | 手工输入参数 |
| created_by | - | created_by | created_by | collector | - | 建议 | 手工输入参数 |
| product | product.name | product.name | 产品名称 | 云智慧数据中心机器人 X1 | - | 必填 | 手工输入参数 |
| product | product.category | product.category | 产品品类 | 智能机器人 / 硬件 | - | 建议 | 手工输入参数 |
| product | product.description | product.description | 产品简介 | 专为数据/智算中心打造的自主巡检机器人，应用于巡检、盘点、随工、接待等场景。支持多模态感知（可见光+红外+气体+声音），全地形自主导航，端云一体作业闭环。可实现早期故障发现率提升 50%、运营事故风险降低 40-55%、巡检效率提升 30%、常规巡检人力减少 30%。 | - | 建议 | 手工输入参数 |
| currency | - | currency | 币种 | CNY | - | 必填 | 手工输入参数 |
| target_customer_id | - | target_customer_id | target_customer_id | target-customer | - | 建议 | 手工输入参数 |
| target_customer_name | - | target_customer_name | target_customer_name | 数据中心目标客户 | - | 建议 | 手工输入参数 |
| price_sensitivity | - | price_sensitivity | price_sensitivity | low | - | 建议 | 手工输入参数 |
| market_size | - | market_size | market_size | 未提供 | - | 建议 | 手工输入参数 |
| target_customer_source_type | - | target_customer_source_type | target_customer_source_type | public | - | 建议 | 手工输入参数 |
| target_customer_source_url | - | target_customer_source_url | target_customer_source_url | manual://产品宣发资料-云智慧X1-2026 | - | 建议 | 手工输入参数 |
| target_customer_source_collected_at | - | target_customer_source_collected_at | target_customer_source_collected_at | 2026-04-07T09:00:00Z | - | 建议 | 手工输入参数 |
| target_customer_source_confidence | - | target_customer_source_confidence | target_customer_source_confidence | 0.68 | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.total_unit_cost | internal_costs.total_unit_cost | 单位总成本 | 174833.33 | - | 必填 | 手工输入参数 |
| internal_costs | internal_costs.material_cost | internal_costs.material_cost | material_cost | 110000 | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.labor_cost | internal_costs.labor_cost | labor_cost | 2800000 | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.overhead_cost | internal_costs.overhead_cost | overhead_cost | 280000 | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.delivery_cost | internal_costs.delivery_cost | delivery_cost | 8000 | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.support_cost | internal_costs.support_cost | support_cost | 5500 | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.source | internal_costs.source.source_type | source_type | manual | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.source | internal_costs.source.source_url | source_url | manual://___ | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.source | internal_costs.source.collected_at | collected_at | 2026-04-07T09:00:00Z | - | 建议 | 手工输入参数 |
| internal_costs | internal_costs.source | internal_costs.source.confidence | confidence | 未提供 | - | 建议 | 手工输入参数 |
| strategy_inputs | strategy_inputs.position | strategy_inputs.position | 竞争定位 | match | - | 建议 | 手工输入参数 |
| strategy_inputs | strategy_inputs.adoption_discount | strategy_inputs.adoption_discount | 价值法折扣系数 | 0.3 | - | 建议 | 手工输入参数 |
| strategy_inputs | strategy_inputs.min_margin | strategy_inputs.min_margin | 最低利润保护系数 | 1.0 | - | 必填 | 手工输入参数 |
| strategy_inputs | strategy_inputs.sales_plan | strategy_inputs.sales_plan.units_h1_2026 | units_h1_2026 | 30 | - | 建议 | 手工输入参数 |
| strategy_inputs | strategy_inputs.sales_plan | strategy_inputs.sales_plan.units_cumulative_target | units_cumulative_target | 100 | - | 建议 | 手工输入参数 |
| strategy_inputs | strategy_inputs.sales_plan | strategy_inputs.sales_plan.planning_horizon_years | planning_horizon_years | 3 | - | 建议 | 手工输入参数 |
| data_quality | data_quality.overall_confidence | data_quality.overall_confidence | overall_confidence | 0.55 | - | 建议 | 手工输入参数 |
| data_quality | data_quality.gaps_requiring_manual_input | data_quality.gaps_requiring_manual_input | gaps_requiring_manual_input | 未提供 | - | 建议 | 手工输入参数 |

## 3. 采集信息总表

### 3.1 competitor/direct
直接竞品用于 Competitive 方法价格带参考；当前以官网公开信息为主，综合可信度中等。
#### 3.1.1 摘要
| 竞品 | 产品 | 价格 | 定价模式 | 价格可信度 | 综合可信度 | 结论备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 千巡科技（深圳）有限公司 | 室内巡检机器人 D02S | 280,000.00 CNY | 一次性采购 | - | 0.55 | 官网公开信息 |
| 上海蒙帕智能科技股份有限公司 | 智能巡检机器人旗舰版 / 专业版 | 350,000.00 CNY | 一次性采购 + 运维服务订阅 | - | 0.55 | 官网公开信息 |
| 武汉金章科技（SEEMSE） | 蜜蜂巡检机器人 | 250,000.00 CNY | 一次性采购 | - | 0.6 | 官网公开信息 |
| 维谛技术（Vertiv） | SmartArgus SARC3A | 400,000.00 CNY | 设备采购或服务订阅 | - | 0.65 | 官网公开信息 |
| 优艾智合（Youibot） | ARIS-IDC 2.0 | 300,000.00 CNY | 一次性采购 | - | 0.65 | 官网公开信息 |
#### 3.1.2 详细信息表
| 类别 | 竞品 | 产品 | 价格 | 价格区间 | 定价模式 | 关键能力 | 价格可信度 | 产品可信度 | 综合可信度 | 来源 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 千巡科技（深圳）有限公司 | 室内巡检机器人 D02S | 280,000.00 CNY | [200000, 350000] | 一次性采购 | 室内SLAM导航（激光雷达+视觉多传感器融合，厘米级语义地图）；可升降云台（覆盖全高度机柜）；高清可见光相机（仪表读数、设备外观采集） | - | - | 0.55 | https://www.kilox.cn/product/D02S | 官网/公开资料 |
| direct | 上海蒙帕智能科技股份有限公司 | 智能巡检机器人旗舰版 / 专业版 | 350,000.00 CNY | [200000, 550000] | 一次性采购 + 运维服务订阅 | 室内激光雷达SLAM导航（远距激光雷达）；42U升降结构（旗舰版，覆盖全高度机柜）；可见光相机 + 工业相机（高精度设备状态采集） | - | - | 0.55 | https://www.moonpac.com/aiops_1 | 官网/公开资料 |
| direct | 武汉金章科技（SEEMSE） | 蜜蜂巡检机器人 | 250,000.00 CNY | [150000, 350000] | 一次性采购 | SLAM激光导航与视觉融合定位；智能仪表与状态灯精确识别（红黄绿蓝）；热敏检测与温度异常告警 | - | - | 0.6 | https://www.seemse.com/products/inspection-robot | 官网/公开资料 |
| direct | 维谛技术（Vertiv） | SmartArgus SARC3A | 400,000.00 CNY | [300000, 500000] | 设备采购或服务订阅 | 多个高精度工业相机阵列（一次成像完成单机柜巡检）；大范围升降臂与灵活云台（全覆盖机房设备）；强大的AI视觉识别与灵敏的热源捕捉能力 | - | - | 0.65 | https://www.vertiv.cn/zh-CN/services-catalog/services/performance-optimization-services/smartargus-sarc3a-inspection-robot/ | 官网/公开资料 |
| direct | 优艾智合（Youibot） | ARIS-IDC 2.0 | 300,000.00 CNY | [250000, 400000] | 一次性采购 | 多功能云台（高度升降与多角度对齐）；热成像、工业相机、360°全景相机；高低超声波传感器与安全激光雷达 | - | - | 0.65 | https://en.youibot.com/products-category/aris-series.html | 官网/公开资料 |

### 3.2 competitor/indirect
间接竞品用于补充价格锚点，当前目录缺失时保持章节并显式标注。
#### 3.2.1 摘要
| 竞品 | 产品 | 价格 | 定价模式 | 价格可信度 | 综合可信度 | 结论备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 当前无数据 | - | - | - | - | - | 当前无采集数据 |
#### 3.2.2 详细信息表
| 类别 | 竞品 | 产品 | 价格 | 价格区间 | 定价模式 | 关键能力 | 价格可信度 | 产品可信度 | 综合可信度 | 来源 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| - | - | - | - | - | - | - | - | - | - | - | - |

### 3.3 market
按 segment 展示 TAM/SAM/SOM 与增长率，作为市场空间与渗透率边界输入。
#### 3.3.1 摘要
| Segment | TAM | SAM | SOM | 3Y CAGR | 可信度 | 使用边界摘要 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| commercial-idc | 4,420,000,000.00 CNY | 1,500,000,000.00 CNY | 200,000,000.00 CNY | 21.6% | 0.45 | - | 全球数据中心机器人市场2024年规模137亿美元，预计2030年达442亿美元，CAGR 21.6%。来源：ResearchAndMarkets(2025)，为付费报告摘要，可信度中等。；中国智能巡检机器人整体市场2025年约27.48亿元，2026年预计31.85亿元，其中电力领域占85%以上，数据中心场景占比较小。来源：智研咨询(2026)，可信度中等。 |
| financial-edc | 10,000,000,000.00 CNY | 3,000,000,000.00 CNY | 300,000,000.00 CNY | 20.0% | 0.4 | - | 政策背书明确：央行《金融科技发展规划》和金监总局《银行业保险业数字金融高质量发展实施方案》均要求深化巡检机器人应用。来源：官方政策文件，可信度高；但政策文件不等于市场规模数据。；工商银行已在嘉定园区及多家一级分行机房落地智能巡检机器人，为行业标杆案例。来源：金融电子化期刊，可信度中等。 |
| telecom-operator | 45,000,000,000.00 CNY | 15,000,000,000.00 CNY | 3,000,000,000.00 CNY | 25.0% | 0.55 | - | 三大运营商2026年算力投资持续加码：中国移动算力网络投资增长62.4%，中国电信算力基础设施投资255亿元（同比+26%）。来源：澎湃新闻2026-03-31，可信度高。；2025年底三大运营商对外服务机架93.8万个，较上年增加10.8万个。来源：工信部公告2026-01-28，可信度高。 |
#### 3.3.2 详细信息表
| Segment | TAM | SAM | SOM | 3Y CAGR | 5Y CAGR | 可信度 | 来源 | 使用边界 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| commercial-idc | 4,420,000,000.00 CNY | 1,500,000,000.00 CNY | 200,000,000.00 CNY | 21.6% | 21.6% | 0.45 | https://finance.yahoo.com/news/data-center-robotics-business-report-101900679.html | - | 全球数据中心机器人市场2024年规模137亿美元，预计2030年达442亿美元，CAGR 21.6%。来源：ResearchAndMarkets(2025)，为付费报告摘要，可信度中等。；中国智能巡检机器人整体市场2025年约27.48亿元，2026年预计31.85亿元，其中电力领域占85%以上，数据中心场景占比较小。来源：智研咨询(2026)，可信度中等。 |
| financial-edc | 10,000,000,000.00 CNY | 3,000,000,000.00 CNY | 300,000,000.00 CNY | 20.0% | 18.0% | 0.4 | https://www.nfra.gov.cn/cn/view/pages/ItemDetail.html?docId=1239741&itemId=928 | - | 政策背书明确：央行《金融科技发展规划》和金监总局《银行业保险业数字金融高质量发展实施方案》均要求深化巡检机器人应用。来源：官方政策文件，可信度高；但政策文件不等于市场规模数据。；工商银行已在嘉定园区及多家一级分行机房落地智能巡检机器人，为行业标杆案例。来源：金融电子化期刊，可信度中等。 |
| telecom-operator | 45,000,000,000.00 CNY | 15,000,000,000.00 CNY | 3,000,000,000.00 CNY | 25.0% | 20.0% | 0.55 | https://www.tmtpost.com/4658418.html | - | 三大运营商2026年算力投资持续加码：中国移动算力网络投资增长62.4%，中国电信算力基础设施投资255亿元（同比+26%）。来源：澎湃新闻2026-03-31，可信度高。；2025年底三大运营商对外服务机架93.8万个，较上年增加10.8万个。来源：工信部公告2026-01-28，可信度高。 |

### 3.4 industry
行业基准用于成本法和风险解释，展示利润率、增长率与成本结构分解。
#### 3.4.1 摘要
| Benchmark Scope | 毛利率基准 | 净利率基准 | 市场增长率 | 成本结构摘要 | 可信度 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| data_center_inspection_robot | 45.0% | 15.0% | 21.7% | material=0.55, labor=0.15, overhead=0.3 | 0.85 | 已将行业基准拆分为泛巡检机器人（general_inspection_robot）和数据中心细分赛道（data_center_inspection_robot）两层，避免负净利率误导 X1 定价。；泛巡检机器人（如电力巡检）受硬件价格战影响，头部企业（如亿嘉和）净利率短期承压（约-12%），毛利率在37%左右。 |
#### 3.4.2 详细信息表
| Benchmark Scope | 毛利率基准 | 净利率基准 | 市场增长率 | 材料占比 | 人工占比 | 制造/管理占比 | 可信度 | 来源 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| data_center_inspection_robot | 45.0% | 15.0% | 21.7% | 0.55 | 0.15 | 0.3 | 0.85 | https://www.grandviewresearch.com/horizon/outlook/data-center-robotics-market/china | 已将行业基准拆分为泛巡检机器人（general_inspection_robot）和数据中心细分赛道（data_center_inspection_robot）两层，避免负净利率误导 X1 定价。；泛巡检机器人（如电力巡检）受硬件价格战影响，头部企业（如亿嘉和）净利率短期承压（约-12%），毛利率在37%左右。 |

### 3.5 pricing
按 segment 汇总 WTP 结果，并展开 notes_by_segment 的关键输入、信号、权重和中间结果。
#### 3.5.1 摘要
| Segment | WTP/目标价格 | 推导口径 | 核心假设 | 可信度 | 来源 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| target-customer | 400,541.00 CNY | 加权融合+边界截断 | notes_by_segment | 0.8 | data/collected/pricing/wtp-summary.yaml | 自动生成 |
#### 3.5.2 详细信息表
| Segment | 关键输入摘要 | signals | weights | 中间结果 | 备注 |
| --- | --- | --- | --- | --- | --- |
| target-customer | fte=None; labor=None; incident=None | {'competitor_avg': 316000.0, 'procurement_avg': 485082.5} | {'competitor_avg': 0.5, 'procurement_avg': 0.5} | {'researched_source_count': 2, 'blended_before_rounding': 400541.25, 'blended_after_rounding': 400541} | data/collected/pricing/wtp-summary.yaml::notes_by_segment |

### 3.6 procurement
优先给出成交汇总结论，再补充项目级明细，支持成交区间和口径复核。
#### 3.6.1 摘要
| Segment | 样本数 | 成交最低价 | 成交均价 | 成交最高价 | 成功率 | 可信度 | 数据周期 | 来源 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| financial-edc | 9 | 3 | 542,740.00 CNY | 4 | 1.0 | 0.82 | 2020-11-24~2026-04-07 | all-projects .yaml |
#### 3.6.2 详细信息表
| Segment | 项目ID | 项目名称 | 状态 | 机器人口径成交价 | 交易日期 |
| --- | --- | --- | --- | --- | --- |
| financial-edc | SZHG20260213 | 总关机房智能巡检机器人采购项目 | 成交 | 380,000.00 CNY | 2026-02-13 |
| financial-edc | JMHG20231025 | 机房智能巡检机器人采购项目 | 成交 | 433,000.00 CNY | 2023-10-25 |
| financial-edc | ZSSB20250000 | 上海分行新大楼机房智能巡检机器人 | 成交 | 597,600.00 CNY | 2025-01-01 |
| financial-edc | TJBHB20241200 | 数据中心巡检机器人采购项目 | 成交 | 535,000.00 CNY | 2024-12-01 |
| financial-edc | DLBANK20240000 | 数据中心机房智能巡检机器人采购项目 | 成交 | 480,000.00 CNY | 2024-01-01 |
| financial-edc | CTDZ_SD20250900 | 2025年巡检机器人试验设备采购项目 | 成交 | 740,000.00 CNY | 2025-09-01 |
| financial-edc | CT_JH20251215_P1 | 2025年数据中心园区智能机器人设备采购项目（标包1：人形机器人） | 成交 | 347,760.00 CNY | 2026-01-15 |
| financial-edc | CT_JH20251215_P2 | 2025年数据中心园区智能机器人设备采购项目（标包2：四足机器人） | 成交 | 367,300.00 CNY | 2026-01-15 |

## 4. 方法解读（图文配合）
### 方法解读 - Cost-Plus
方法适用性结论：适用。输入完整，成本与行业毛利基准可用。
输入数据说明：data/artifacts/market-context.json::internal_costs.total_unit_cost；data/artifacts/market-context.json::industry_benchmarks.avg_gross_margin。
计算过程讲解：1) 读取 unit_cost。2) 读取 gross_margin。3) 执行 price = unit_cost * (1 + margin)。
结果解读：形成成本可持续报价底座，适合作为最低可接受定价参考。
风险与不确定性：行业毛利率来自基准统计，若样本偏差会影响绝对值。
![cost-plus](pricing-report-assets/cost-plus.png)
图示说明：该图展示了成本输入、毛利假设、公式推导与输出价格的一一对应关系。

### 方法解读 - Value-Based
方法适用性结论：适用。两个 segment 均有 WTP。
输入数据说明：data/artifacts/market-context.json::segments[].avg_willingness_to_pay；data/raw/manual-input.user-form.yaml::strategy_inputs.adoption_discount。
计算过程讲解：1) 提取各 segment 的 WTP。2) 读取 adoption_discount。3) 计算 price = WTP * (1 - discount)。
结果解读：反映客户价值上限在落地折扣后的可执行价格。
风险与不确定性：WTP 受历史区间与输入假设影响较大。
![value-based](pricing-report-assets/value-based.png)
图示说明：该图强调从 WTP 到折扣落地价的映射，并标注关键参数来源。

### 方法解读 - Competitive
方法适用性结论：适用。竞品价格样本数为 5。
输入数据说明：data/artifacts/market-context.json::competitor_prices[].price；data/raw/manual-input.user-form.yaml::strategy_inputs.position。
计算过程讲解：1) 聚合竞品价格样本。2) 计算中位价并识别低可信样本。3) 根据 position 施加偏移得到参考价。
结果解读：提供市场可比价格锚点，适合与成本底线联合使用。
风险与不确定性：竞品可信度偏中低，建议仅作参考带。
![competitive](pricing-report-assets/competitive.png)
图示说明：该图展示了竞品筛选、可信度判断和策略偏移的串联逻辑。

### 方法解读 - Penetration
方法适用性结论：适用。成本底线与竞品最低价均可得。
输入数据说明：data/artifacts/market-context.json::internal_costs.total_unit_cost；data/raw/manual-input.user-form.yaml::strategy_inputs.min_margin；data/artifacts/market-context.json::competitor_prices[].price。
计算过程讲解：1) 计算 cost_floor = unit_cost * (1 + min_margin)。2) 计算 target = lowest_competitor * 0.90。3) 取 final = max(cost_floor, target)。
结果解读：确保渗透策略不跌破利润保护底线。
风险与不确定性：min_margin 较高会抬高渗透价，需结合市场策略。
![penetration](pricing-report-assets/penetration.png)
图示说明：该图突出底价保护与竞品导向目标价的合并决策。

### 方法解读 - Dynamic
方法适用性结论：不适用。缺少 demand_signals.elasticity_estimate。
输入数据说明：data/artifacts/market-context.json::demand_signals.*（当前缺失弹性估计）。
计算过程讲解：1) 读取 base_price。2) 读取 trend 与 elasticity。3) 计算动态调价乘数并输出动态价。
结果解读：当前仅保留模板，待需求信号补齐后启用。
风险与不确定性：若强行启用会引入高不确定性。
![dynamic](pricing-report-assets/dynamic.png)
图示说明：该图用于说明动态因子链路，目前仅作为待启用模板。

## 6. 各定价方法计算逻辑图
![cost-plus](pricing-report-assets/cost-plus.png)
![value-based](pricing-report-assets/value-based.png)
![competitive](pricing-report-assets/competitive.png)
![penetration](pricing-report-assets/penetration.png)
![dynamic](pricing-report-assets/dynamic.png)

说明：流程图 Mermaid 源码已输出到 data/reference/pricing-report-mermaid.md，可进一步渲染真实 PNG/SVG。

## 附录 A：人工输入完整扁平表

| 类别 | 字段路径 | 当前值 | 单位/枚举 | 说明 |
| --- | --- | --- | --- | --- |
| schema_version | schema_version | 1.0.0 | - | 手工输入字段 |
| artifact_type | artifact_type | market-context | - | 手工输入字段 |
| run_id | run_id | 未提供 | - | 手工输入字段 |
| created_at | created_at | 未提供 | - | 手工输入字段 |
| created_by | created_by | collector | - | 手工输入字段 |
| product | product.name | 云智慧数据中心机器人 X1 | - | 手工输入字段 |
| product | product.category | 智能机器人 / 硬件 | - | 手工输入字段 |
| product | product.description | 专为数据/智算中心打造的自主巡检机器人，应用于巡检、盘点、随工、接待等场景。支持多模态感知（可见光+红外+气体+声音），全地形自主导航，端云一体作业闭环。可实现早期故障发现率提升 50%、运营事故风险降低 40-55%、巡检效率提升 30%、常规巡检人力减少 30%。 | - | 手工输入字段 |
| currency | currency | CNY | - | 手工输入字段 |
| target_customer_id | target_customer_id | target-customer | - | 手工输入字段 |
| target_customer_name | target_customer_name | 数据中心目标客户 | - | 手工输入字段 |
| price_sensitivity | price_sensitivity | low | - | 手工输入字段 |
| market_size | market_size | 未提供 | - | 手工输入字段 |
| target_customer_source_type | target_customer_source_type | public | - | 手工输入字段 |
| target_customer_source_url | target_customer_source_url | manual://产品宣发资料-云智慧X1-2026 | - | 手工输入字段 |
| target_customer_source_collected_at | target_customer_source_collected_at | 2026-04-07T09:00:00Z | - | 手工输入字段 |
| target_customer_source_confidence | target_customer_source_confidence | 0.68 | - | 手工输入字段 |
| internal_costs | internal_costs.total_unit_cost | 174833.33 | - | 手工输入字段 |
| internal_costs | internal_costs.material_cost | 110000 | - | 手工输入字段 |
| internal_costs | internal_costs.labor_cost | 2800000 | - | 手工输入字段 |
| internal_costs | internal_costs.overhead_cost | 280000 | - | 手工输入字段 |
| internal_costs | internal_costs.delivery_cost | 8000 | - | 手工输入字段 |
| internal_costs | internal_costs.support_cost | 5500 | - | 手工输入字段 |
| internal_costs | internal_costs.source.source_type | manual | - | 手工输入字段 |
| internal_costs | internal_costs.source.source_url | manual://___ | - | 手工输入字段 |
| internal_costs | internal_costs.source.collected_at | 2026-04-07T09:00:00Z | - | 手工输入字段 |
| internal_costs | internal_costs.source.confidence | 未提供 | - | 手工输入字段 |
| strategy_inputs | strategy_inputs.position | match | - | 手工输入字段 |
| strategy_inputs | strategy_inputs.adoption_discount | 0.3 | - | 手工输入字段 |
| strategy_inputs | strategy_inputs.min_margin | 1.0 | - | 手工输入字段 |
| strategy_inputs | strategy_inputs.sales_plan.units_h1_2026 | 30 | - | 手工输入字段 |
| strategy_inputs | strategy_inputs.sales_plan.units_cumulative_target | 100 | - | 手工输入字段 |
| strategy_inputs | strategy_inputs.sales_plan.planning_horizon_years | 3 | - | 手工输入字段 |
| data_quality | data_quality.overall_confidence | 0.55 | - | 手工输入字段 |
| data_quality | data_quality.gaps_requiring_manual_input | 未提供 | - | 手工输入字段 |
