# XPrice 定价报告 Spec（飞书文档版）

## 1. 目标

本 spec 用于约束后续“定价报告”生成格式，确保报告内容可审计、可复核、可追溯到人工输入、采集数据和各定价方法的推导逻辑。

本 spec 以“飞书文档直接呈现”为第一目标，而不是通用 Markdown 排版。

默认输出分为两层：

1. 飞书友好的 Markdown 正文
2. 流程图图片资源（PNG 或 SVG）

建议默认输出路径：

- 正文：`data/reference/pricing-report.md`
- 图资源目录：`data/reference/pricing-report-assets/`

## 2. 数据来源

生成报告时，按以下优先级读取数据：

1. `data/artifacts/final-recommendation.json`：最终推荐价、可接受区间、最终结论
2. `data/artifacts/price-proposal.json`：各定价方法结果、综合推荐、方法说明
3. `data/artifacts/market-context.json`：人工输入合并结果、采集数据标准化结果
4. `data/raw/manual-input.user-form.yaml`：人工输入原始表单
5. `data/collected/**/*.yaml`：各类采集原始 YAML

如果上层 artifact 缺失，则向下回退到原始 YAML，但不得编造不存在的字段。

## 3. 飞书文档呈现原则

为了保证内容能直接粘贴或导入飞书文档，报告生成时必须遵循以下约束：

1. 正文只使用飞书稳定支持的结构：标题、正文、表格、图片、引用块、分割线。
2. 不依赖 HTML、内嵌样式、复杂嵌套列表。
3. 正文中的流程图不以 Mermaid 源码直接呈现，而是以图片呈现；Mermaid 源码可作为附录保留。
4. 主表尽量控制在 5 到 8 列，超过 8 列的内容必须拆表。
5. 单个表格建议不超过 12 行主字段说明；超长明细应拆成“摘要表 + 明细表”。
6. 每个二级章节开头先给 2 到 4 句摘要，再放表格或图片，避免飞书中出现大块无解释数据。

## 4. 报告固定结构

报告必须按以下顺序输出，不可调整主章节顺序。

### 4.1 封面与摘要

必须包含：

- 报告标题：`XPrice 定价报告 - {产品名}`
- 生成日期
- 产品名称
- 目标币种
- 当前覆盖的细分 segment 列表
- 一段 3 到 5 句的摘要，说明本次报告的结论范围与主要依据

飞书展示要求：

- 封面之后先给一个不超过 6 行的“执行摘要”。
- 不在封面区域放大表格。

### 4.2 定价方法总表

这是报告的第一张核心总表。必须逐一列出当前系统涉及的每种定价方法。

默认方法清单：

1. Cost-Plus
2. Value-Based
3. Competitive
4. Penetration
5. Dynamic

如果存在综合推荐结果，可额外增加一行：`Final Recommendation`。

飞书正文主表列固定如下：

| 方法 | 是否适用 | 定价结果 | 计算讲解 |
| --- | --- | --- | --- |

字段要求：

- `方法`：使用方法英文名，可在括号中补中文名。
- `是否适用`：`是` / `否`；若为 `否`，需在“计算讲解”中写明原因。
- `定价结果`：输出单值价格，币种与报告保持一致；若不可用写 `N/A`。
- `计算讲解`：必须按“公式 + 代入 + 中间值 + 结果”写清楚，至少 1 行；若有多个 segment，每个 segment 分行展示。

写法要求：

- 不只写公式，要写业务解释。
- 不只写“使用竞品价格”，要写“使用了哪些竞品、价格可信度是否偏低”。
- 若方法因输入缺失不适用，必须展示缺失字段。

飞书展示要求：

- 这是正文第一张大表。
- `计算讲解` 列不得只放英文 rationale，必须包含中文业务解释。
- 输入来源、风险与限制不再放在本总表中，统一下沉到“4.5 方法解读”章节展开。

### 4.3 人工输入信息总表

这一章必须输出“完整参数表（扁平化）”，来源于 `data/raw/manual-input.user-form.yaml`，用于完整展示人工输入。

飞书正文采用两层结构：

1. 正文放“人工输入完整参数表（扁平化）”
2. 如需补充分类浏览，可在附录增加按模块重排版本，但不是强制项

正文完整参数表列固定如下：

| 类别 | 字段路径 | 当前值 | 单位/枚举 | 说明 |
| --- | --- | --- | --- | --- |

扁平化规则：

- `类别`：取一级业务主题，如 `product`、`segments`、`strategy_inputs`、`sales_plan`、`internal_costs`。
- `字段路径`：使用点路径，例如 `product.name`、`segments[0].segment_id`、`internal_costs.total_unit_cost`。
- `当前值`：保留原始值，不做推断。
- `单位/枚举`：如 `CNY`、`台`、`年`、`low/medium/high`。
- `说明`：对该字段的业务含义做简要解释；若字段来自公式换算，应说明换算口径。

展示要求：

- 不得遗漏任何用户显式填写的字段。
- 若字段为空但在 YAML 中存在，显示为 `未提供`。
- 若字段是列表，按 `；` 拼接。
- 若字段是对象且不适合完全展开，必须继续下钻展开到叶子字段，不允许直接显示整段 JSON/YAML。

飞书展示要求：

- 正文必须给出完整参数表，不允许只给“摘要版”。
- 正文默认直接展示扁平化结果，按 `类别` 字段排序或分组即可，不再要求层次化表头。
- 若附录继续保留其他视图，其内容不得与正文扁平表冲突。

### 4.4 采集信息总表

这一章必须把 `data/collected/` 下的 YAML 按类别整理成表格。每一类采集数据必须同时包含：

1. 2 到 4 句“摘要说明”（结论 + 证据质量）
2. 一张摘要表
3. 一张详细信息表（字段级）

建议按以下顺序输出：

1. `competitor/direct`
2. `competitor/indirect`
3. `market`
4. `industry`
5. `pricing`
6. `procurement`

如果某一类目录不存在或为空，保留该小节，并注明“当前无数据”。

#### 4.4.1 Competitor 表

直接竞品与间接竞品分别出表，且每类均需“摘要 + 明细”两张表。

飞书正文摘要表列固定如下：

| 竞品 | 产品 | 价格 | 定价模式 | 价格可信度 | 综合可信度 | 结论备注 |
| --- | --- | --- | --- | --- | --- | --- |

如需完整展示，再补一张明细表，列如下：

| 类别 | 竞品 | 产品 | 价格 | 价格区间 | 定价模式 | 关键能力 | 价格可信度 | 产品可信度 | 综合可信度 | 来源 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

字段映射规则：

- `类别`：`direct` 或 `indirect`
- `竞品`：`competitor_name`
- `产品`：`product_name`
- `价格`：`pricing.suggested_price`
- `价格区间`：`pricing.price_range`
- `定价模式`：`pricing.pricing_model`
- `关键能力`：从 `features` 中抽取 3 到 6 个最能区分竞争力的点，用 `；` 连接
- `价格可信度`：优先读取结构化字段；若尚无结构化字段，则从 `analyst_notes` 中提取并标注“来自备注”
- `产品可信度`：同上
- `综合可信度`：`_metadata.confidence`
- `来源`：`_metadata.source_url`；必须完整保留，URL 过长时正文显示域名，完整链接放附录
- `价格可信度`：`_metadata.price_confidence`（或从 `analyst_notes` 中提取并标注"来自备注"）
- `产品可信度`：同上
- `综合可信度`：`_metadata.confidence`，显示为 `0.xx`，括号中补 `High/Medium/Low`
- `备注`：写明"官网/新闻/估算/未询价验证"等关键信息

飞书展示要求：

- 正文优先放摘要表。
- `关键能力` 仅保留 3 个以内最关键点。
- `来源 URL` 和 `综合可信度` 是详细信息表的**必须列**，不得省略。
- `来源` 若 URL 太长，可在正文写来源域名，完整链接放附录或脚注说明。

#### 4.4.2 Market 表

按 segment 一行输出，必须提供摘要表与扩展明细表两层。

飞书正文表格列固定如下：

| Segment | TAM | SAM | SOM | 3Y CAGR | 可信度 | 使用边界摘要 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |

若需要完整明细，再追加一张扩展表：

| Segment | TAM | SAM | SOM | 3Y CAGR | 5Y CAGR | 可信度 | 来源 | 使用边界 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

字段映射：

- `TAM`：`market_value.total_addressable_value`
- `SAM`：`market_value.serviceable_addressable_value`
- `SOM`：`market_value.serviceable_obtainable_value`
- `3Y CAGR` / `5Y CAGR`：`growth.cagr_3y` / `growth.cagr_5y`
- `可信度`：`_metadata.confidence`
- `来源`：`_metadata.source_url`
- `使用边界`：`data_usage_boundary` 相关说明
- `备注`：`notes`

#### 4.4.3 Industry 表

按 benchmark scope 一行输出。若只有一个 benchmark 文件但包含多个 scope，则每个 scope 单独一行。必须提供摘要表与明细表。

飞书正文表格列固定如下：

| Benchmark Scope | 毛利率基准 | 净利率基准 | 市场增长率 | 成本结构摘要 | 可信度 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |

完整明细表列如下：

| Benchmark Scope | 毛利率基准 | 净利率基准 | 市场增长率 | 材料占比 | 人工占比 | 制造/管理占比 | 可信度 | 来源 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

#### 4.4.4 Pricing/WTP 表

若 `data/collected/pricing/` 下存在有效文件，则按 segment 一行展示。必须提供摘要表与明细表：

- 摘要表：用于快速展示每个 segment 的 WTP 与可信度
- 明细表：展示 `notes_by_segment` 中的核心计算字段（inputs/signals/weights/intermediate_results），并列出每个信号的来源 URL 与置信度

摘要表列固定如下：

| Segment | WTP/目标价格 | 推导口径 | 核心假设 | 可信度 | 来源文件 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |

详细信息表列固定如下：

| Segment | 信号名 | 信号均值 | 权重 | 样本数 | 来源 URL | 置信度 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |

字段映射规则：

- `信号名`：如 `competitor_avg`、`procurement_avg`
- `信号均值`：各来源的计算均值
- `权重`：`notes_by_segment.weights[signal]`
- `样本数`：参与计算的原始价格条目数
- `来源 URL`：列出信号对应的原始采集文件或 URL，多个用 `；` 连接，来自 `source_manifest`
- `置信度`：`_metadata.confidence`；若不同信号来源各有评分，应分别列出
- `备注`：写明采集方式（询价/公告/官网）及可信度影响说明

#### 4.4.5 Procurement 表

优先输出“汇总表”；同时必须提供项目级详细信息表。若项目条目过多，明细表可放附录，但正文需给出摘要结论。

正文汇总表列固定如下：

| Segment | 样本数 | 成交最低价 | 成交均价 | 成交最高价 | 成功率 | 可信度 | 数据周期 | 来源 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
项目级详细信息表列固定如下：

| 项目ID | 项目名称 | 行业 | 买方 | 机型 | 数量 | 成交价 | 交易日期 | 采购方式 | 完整度评分 | 置信度 | 来源 URL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

字段映射规则：

- `项目ID`：`project_id`
- `项目名称`：`project_name`
- `行业`：`organization.buyer_industry`
- `买方`：`organization.buyer_name`
- `机型`：`description.equipment_type`
- `数量`：`description.quantity`
- `成交价`：`transaction.robot_transaction_price`；若为空，取 `transaction.transaction_price`
- `交易日期`：`transaction.transaction_date`
- `采购方式`：`procurement.procurement_method`
- `完整度评分`：`data_quality.completeness_score`，显示为 `0.xx`
- `置信度`：`data_quality.confidence`，显示为 `0.xx`，括号中补 `High/Medium/Low`
- `来源 URL`：`source.source_url`；若 URL 过长，正文显示域名，完整 URL 放入备注或附录

展示要求：

- `置信度` 和 `完整度评分` 均为必须列，不得省略。
- 对含系统集成的项目（非纯硬件），必须在备注列注明"含集成"并说明对纯硬件参考价的影响。
- 对多台合计价格的项目，必须在备注列注明台数并标注单台均价。
### 4.5 方法解读（图文配合）

这一章为强制章节。每一种定价方法都必须包含“文字解读 + 对应流程图图片”。

每个方法小节必须包含以下块：

1. 方法适用性结论（1 到 2 句）
2. 输入数据说明（列出来源文件和关键字段）
3. 计算过程讲解（按步骤说明，不少于 3 步）
4. 结果解读（价格含义、业务建议）
5. 风险与不确定性（至少 1 条）
6. 对应流程图图片（来自 `pricing-report-assets/*.png`）

建议的小节标题格式：

- `### 方法解读 - Cost-Plus`
- `### 方法解读 - Value-Based`
- `### 方法解读 - Competitive`
- `### 方法解读 - Penetration`
- `### 方法解读 - Dynamic`

## 5. YAML 转表格规范

所有采集 YAML 转表格时，必须遵循以下规则：

1. 一张表优先表达“业务实体”，而不是逐字段逐行罗列。
2. 优先一行一个实体，如一个竞品、一个 segment、一个 benchmark scope、一个 procurement 汇总对象。
3. 数组值用 `；` 连接；若数组过长，只展示前 5 项，后面追加 `等`。
4. 金额统一显示为带千分位的数值；若原始单位不明确，不得私自换算。
5. 置信度统一显示为 `0.xx`，括号中补 `High/Medium/Low`；所有详细信息表必须包含 `置信度` 列，不得省略。
6. 来源字段必须保留完整 URL 或文件路径；所有详细信息表必须包含 `来源 URL` 列，不得省略。
7. 备注字段优先承载不规则信息，不要把长段 YAML 原样粘贴到主列。
8. 若同一实体存在“综合可信度”和“价格可信度/产品可信度”，必须同时展示，不能只保留一个。
9. 飞书正文优先使用摘要表；完整字段表放附录。
10. URL 过长时，正文可只显示来源名称或域名，完整 URL 放附录说明。

## 6. 各定价方法的计算逻辑图要求

报告必须为每一种定价方法输出一张流程图图片，正文中直接插入图片；如需要保留 Mermaid 源码，放在附录。

图文联动要求：

1. 每张图必须在“4.5 方法解读”中被正文引用，不允许仅在附录出现。
2. 图中节点与“计算讲解”字段必须一一可回溯（同名公式或同义字段）。
3. 图下方必须有 1 到 2 句中文解释，说明该图如何支撑该方法结论。

正文图必须标识：

- 使用了哪些输入数据
- 输入来自哪个文件/字段
- 中间推导逻辑
- 关键判断条件
- 最终输出价格
- 主要不确定性或置信度提醒

图的生成要求：

1. 先生成 Mermaid 源码，格式统一使用 `flowchart TD`
2. 再渲染为 PNG 或 SVG
3. 飞书正文中插入渲染后的图片，不直接展示 Mermaid 代码块

建议命名：

- `pricing-report-assets/cost-plus.png`
- `pricing-report-assets/value-based.png`
- `pricing-report-assets/competitive.png`
- `pricing-report-assets/penetration.png`
- `pricing-report-assets/dynamic.png`

### 6.1 图节点类型

统一使用以下四类节点：

- `数据输入`：矩形，节点名中带字段路径和数值
- `规则/假设`：圆角矩形，写明策略参数或阈值
- `计算/推导`：菱形或矩形，写明公式或筛选逻辑
- `输出`：加粗标识最终价格或区间

飞书展示要求：

- 单张图宽度适配文档正文，不要生成超宽横图。
- 复杂图拆成 6 到 10 个核心节点，避免飞书中字体过小无法阅读。

### 6.2 节点标注要求

每张图至少包含以下标注信息：

- 文件来源，例如 `manual-input.user-form.yaml`、`market-context.json`
- 字段路径，例如 `internal_costs.total_unit_cost`
- 关键值，例如 `174833.33 CNY`
- 风险提示，例如 `price_confidence = 0.35，价格仅为估算`

### 6.3 各方法必须体现的关键逻辑

#### Cost-Plus

必须体现：

- `internal_costs.total_unit_cost`
- `industry_benchmarks.avg_gross_margin` 或默认 margin
- 成本加成公式
- 输出价格

#### Value-Based

必须体现：

- `segments[].avg_willingness_to_pay`
- `strategy_inputs.adoption_discount`
- 折扣后的价格推导
- 若缺失 WTP，必须在图中标注“不适用”

#### Competitive

必须体现：

- 竞品价格输入集合
- 对竞品价格的筛选或降权逻辑
- `position` 策略，例如 `undercut` / `match` / `premium`
- 参考价带或中位数的形成逻辑
- 输出价格

特别要求：

- 若竞品价格可信度偏低，图中必须显式画出“低可信价格仅作弱参考”或“低可信价格被过滤/降权”的节点。

#### Penetration

必须体现：

- `total_unit_cost`
- `min_margin`
- 最低可接受价格 `cost_floor`
- 最低竞品价
- `target = lowest_competitor × 0.90`
- `final = max(cost_floor, target)`

#### Dynamic

必须体现：

- 基础价格来源
- `demand_signals.trend_direction`
- `demand_signals.elasticity_estimate`
- 调价乘数
- 输出价格

### 6.4 Mermaid 图模板

后续生成报告时，每种方法默认使用如下模板，再替换为真实字段和值：

```mermaid
flowchart TD
    A[数据输入: internal_costs.total_unit_cost = 174833.33\n来源: market-context.json] --> B[规则: min_margin = 1.00\n来源: manual-input.user-form.yaml]
    C[数据输入: competitor_prices.lowest = 250000\n来源: market-context.json] --> D[推导: target = lowest_competitor * 0.90]
    A --> E[推导: cost_floor = total_unit_cost * (1 + min_margin)]
    B --> E
    D --> F[决策: final = max(cost_floor, target)]
    E --> F
    F --> G[输出: penetration_price = 225000]
    C --> H[风险提示: 价格可信度偏低时仅作弱参考]
```

Mermaid 源码仅作为中间产物，不作为飞书正文最终表现形式。

## 7. 飞书正文块级结构规范

飞书正文建议按以下块顺序生成：

1. 一级标题
2. 执行摘要段落
3. 分割线
4. 二级标题
5. 2 到 4 句说明段落
6. 摘要表
7. 单张流程图图片
8. 关键结论或风险提示段落

禁止做法：

1. 正文连续插入 3 张以上大表不加解释。
2. 正文直接粘贴完整 YAML。
3. 正文直接粘贴 Mermaid 源码替代图片。
4. 单段超过 8 行的大段说明。

## 8. 表达与格式要求

1. 报告主体语言为中文。
2. 方法名、字段路径、文件名保留英文。
3. 所有金额默认显示币种。
4. 百分比字段显示为百分比形式，如 `21.7%`；必要时可附原始小数值。
5. 不允许出现“约等于”“大概”这类无来源模糊表述，除非原始数据本身就是估算，并明确写出“估算”。
6. 所有结论性描述必须能回指到表格或图中的字段。
7. 对低可信度数据，必须写清其影响范围，例如“仅影响 Competitive 参考带，不影响成本底线”。
8. 飞书正文优先短段落，不用超过三级标题。
9. 正文中每个二级章节建议控制在 1 张摘要表 + 1 张图 + 少量解释段落。

## 9. 缺失与冲突处理

1. 如果方法缺少必要输入，仍需保留该方法的小节，并标记为 `不适用`。
2. 如果原始 YAML 与 artifact 中同一字段不一致，优先展示 artifact 当前生效值，并在备注中补充原始 YAML 值。
3. 如果采集数据存在明显低可信估算，必须在表格和流程图中同时体现。
4. 如果某类采集信息为空，不删除该章节，直接写“当前无采集数据”。

## 10. 最终产物定义

后续按本 spec 生成的报告，最少必须包含以下四部分：

1. 定价方法总表
2. 人工输入信息总表
3. 各类采集信息表格
4. 方法解读（图文配合）
5. 每种定价方法的计算逻辑图

如存在最终推荐结果，建议追加“最终推荐价与建议价格带”结论小节，但该小节不替代上述四个必选部分。

最终产物建议至少包含以下文件：

1. `data/reference/pricing-report.md`：飞书可粘贴正文
2. `data/reference/pricing-report-assets/*.png`：流程图图片资源
3. 可选 `data/reference/pricing-report-mermaid.md`：Mermaid 源码附录

## 11. 增强功能门控（飞书导出）

“生成飞书文档”属于增强功能，不属于默认强制流程。

标准流程必须是：

1. 先完成本地报告生成
2. 再提示用户是否生成飞书文档
3. 用户明确同意后才执行飞书导出

标准提示文案：

`报告已生成：data/reference/pricing-report.md。是否同步生成飞书文档？[是/否]`

行为约束：

1. 用户选择 `否`：流程结束，不调用飞书 API。
2. 用户选择 `是`：执行飞书导出流程。
3. 无用户明确确认：默认不导出。

详细实现规范见：`data/reference/feishu-exporter.spec.md`