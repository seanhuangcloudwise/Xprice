# XPrice 实用说明 + 改造为其它产品报价说明

本文分两部分：
- 第一部分：如何在当前项目中稳定产出可审计的报价结果。
- 第二部分：如何把这套流程改造到其它产品/行业。

## 1. XPrice 实用说明（当前项目）

### 1.1 先理解产物流水线

XPrice 的核心是 5 个标准产物，按顺序衔接：

1. `market-context.json`（数据上下文）
2. `price-proposal.json`（策略报价）
3. `regression-report.json`（统计校验）
4. `llm-challenges.json`（多模型挑战）
5. `final-recommendation.json`（最终建议）

建议把这 5 个文件当作一次报价任务的审计链路。

### 1.2 最小可用操作流程

1. 填写人工输入
   - 编辑 `data/raw/manual-input.user-form.yaml`
   - 最低必填建议：`product`、`currency`、`target_customer_*`、`internal_costs.total_unit_cost`、`data_quality.overall_confidence`

2. 检查采集数据目录
   - 竞品：`data/collected/competitor/direct/`、`data/collected/competitor/indirect/`
   - 行业基准：`data/collected/industry/benchmarks.yaml`
   - 市场与 WTP：`data/collected/market/`、`data/collected/pricing/wtp-summary.yaml`

3. 运行整合与报告生成

```bash
python -m src.orchestration.data_loader
```

这个命令会做两件事：
- 合并人工输入 + 采集数据，输出 `data/artifacts/market-context.json`
- 基于当前数据生成报告（`data/reference/pricing-report.md`）

4. 运行测试（建议每次改造后执行）

```bash
pytest
```

### 1.3 实用填写策略（避免返工）

1. 先填“可跑通最小集”，再补增强字段
   - 先保证可得到首版价格带，再逐步补齐 WTP、竞品功能、需求弹性。

2. 对成本字段保持口径一致
   - `internal_costs.total_unit_cost` 必须与分项口径一致，否则成本法和渗透法会偏差。

3. 明确策略参数归属
   - `strategy_inputs` 不在 market-context schema 的硬约束中，但会被策略层使用。
   - 常见先验：`position`、`adoption_discount`、`min_margin` 先和业务方对齐。

4. 信心分不要“拍脑袋”
   - `data_quality.overall_confidence` 建议按证据完备性给分，后续可用于审计解释。

### 1.4 常见问题排查

1. 报价结果不可信
   - 先看 `total_unit_cost` 是否正确、竞品样本是否过少、WTP 是否缺失。

2. competitive / penetration 不生效
   - 多数是 `competitor_prices` 数据为空，或样本质量太低。

3. value_based 偏离业务预期
   - 检查 `avg_willingness_to_pay` 与 `adoption_discount` 是否同时合理。

4. 审计链路不完整
   - 检查数据来源字段（`source_type`、`source_url`、`confidence`、`collected_at`）是否齐全。

## 2. 改造为其它产品报价说明

以下方案适用于“同框架迁移到新产品线/新行业”。

### 2.1 改造边界：哪些应复用，哪些应替换

建议复用：
- 5 阶段产物流水线与 JSON Schema 思路
- 5 种定价方法论框架（cost-plus / value-based / competitive / penetration / dynamic）
- 回归校验 + 多模型挑战 + 最终综合机制

建议替换：
- 人工表单字段示例值与业务术语
- 采集源目录中的行业样本
- 方法权重、阈值、风险规则（按新行业重标定）

### 2.2 迁移步骤（推荐顺序）

1. 定义新产品的最小输入集
   - 从 `data/raw/manual-input.user-form.yaml` 复制一份新业务模板（先改注释和示例，不急着改代码）。

2. 确认 schema 兼容策略
   - 如果新产品仍可映射到现有 `market-context` 字段，优先不改 schema。
   - 只有出现“无法表达的关键业务字段”时，再扩展 `schemas/market-context.schema.json`。

3. 改造数据整合层
   - 在 `src/orchestration/data_loader.py` 中新增新行业采集数据的加载与映射逻辑。
   - 优先新增函数，不直接破坏已有字段语义。

4. 校准策略层参数
   - 在 `src/domain/` 对应方法中调整行业参数区间（如毛利基准、折扣、弹性范围）。
   - 原则：价格计算必须保持确定性，不能依赖 LLM 直接产价。

5. 校准校验与风控阈值
   - 在 `src/validation/` 根据新行业统计特性调整阈值。
   - 关注 R²、MAPE、弹性区间是否符合真实业务波动。

6. 更新测试与样例数据
   - 在 `tests/` 增加新产品样例，覆盖最小路径与典型边界场景。

### 2.3 两种改造模式

1. 轻量改造（推荐先做）
   - 不改 schema。
   - 只替换采集样本、人工输入模板、策略参数。
   - 适合同类产品线快速复制。

2. 深度改造（必要时）
   - 扩展 schema + 调整编排 + 增加新方法或新评分因子。
   - 适合商业模式差异很大的产品（如硬件一次性销售迁移到订阅制 SaaS）。

### 2.4 改造验收清单

一次改造完成后，至少确认以下 8 项：

1. 能稳定生成 5 个标准产物。
2. 所有产物通过 schema 校验。
3. 价格结果可回溯到输入字段与公式。
4. 异常样本不会导致价格崩溃（有兜底逻辑）。
5. 回归指标在业务允许区间内。
6. 多模型挑战能定位高风险条目。
7. 最终建议包含风险说明与执行条件。
8. 测试通过（至少单测 + 一条集成链路）。

## 3. 推荐落地节奏（两周版）

1. 第 1-2 天：确认新产品输入口径与数据源
2. 第 3-5 天：完成 data_loader 映射与样本准备
3. 第 6-8 天：完成策略参数和阈值校准
4. 第 9-10 天：补测试、跑全链路、生成首版建议

如果你愿意，我下一步可以直接给你一版“某个具体产品”的改造模板（字段、样例值、参数区间一次配好），你只要填业务数据即可运行。
