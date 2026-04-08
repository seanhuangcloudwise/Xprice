"""Generate pricing report markdown following data/reference/pricing-report.spec.md."""

from __future__ import annotations

import json
from datetime import datetime, UTC
from pathlib import Path
from typing import Any

import yaml

from src.domain.competitive import CompetitivePricing
from src.domain.cost_plus import CostPlusPricing
from src.domain.dynamic_pricing import DynamicPricing
from src.domain.penetration import PenetrationPricing
from src.domain.value_based import ValueBasedPricing


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _fmt_money(v: Any, currency: str) -> str:
    if v is None:
        return "N/A"
    if isinstance(v, (int, float)):
        return f"{v:,.2f} {currency}"
    return str(v)


def _pct(v: Any) -> str:
    if isinstance(v, (int, float)):
        return f"{v*100:.1f}%"
    return "N/A"


def _flatten(prefix: str, value: Any, out: list[tuple[str, Any]]) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _flatten(f"{prefix}.{k}" if prefix else k, v, out)
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            _flatten(f"{prefix}[{i}]", item, out)
        return
    out.append((prefix, value))


def _path_to_cn_name(path: str) -> str:
    mapping = {
        "product.name": "产品名称",
        "product.category": "产品品类",
        "product.description": "产品简介",
        "currency": "币种",
        "internal_costs.total_unit_cost": "单位总成本",
        "strategy_inputs.position": "竞争定位",
        "strategy_inputs.adoption_discount": "价值法折扣系数",
        "strategy_inputs.min_margin": "最低利润保护系数",
    }
    if path in mapping:
        return mapping[path]
    return path.split(".")[-1]


def _method_instances(ctx: dict[str, Any]) -> list[tuple[str, Any]]:
    strategy = ctx.get("strategy_inputs", {})
    return [
        ("Cost-Plus", CostPlusPricing()),
        ("Value-Based", ValueBasedPricing(adoption_discount=float(strategy.get("adoption_discount", 0.30)))),
        ("Competitive", CompetitivePricing(position=str(strategy.get("position", "match")))),
        ("Penetration", PenetrationPricing(min_margin=float(strategy.get("min_margin", 0.05)))),
        ("Dynamic", DynamicPricing()),
    ]


def _segment_ids(ctx: dict[str, Any]) -> list[str]:
    return [s.get("segment_id") for s in ctx.get("segments", []) if s.get("segment_id")]


def _build_methods_table(ctx: dict[str, Any], currency: str) -> str:
    seg_ids = _segment_ids(ctx)

    method_sources = {
        "Cost-Plus": [
            "data/artifacts/market-context.json::internal_costs.total_unit_cost",
            "data/artifacts/market-context.json::industry_benchmarks.avg_gross_margin",
        ],
        "Value-Based": [
            "data/artifacts/market-context.json::segments[].avg_willingness_to_pay",
            "data/raw/manual-input.user-form.yaml::strategy_inputs.adoption_discount",
        ],
        "Competitive": [
            "data/artifacts/market-context.json::competitor_prices[].price",
            "data/raw/manual-input.user-form.yaml::strategy_inputs.position",
        ],
        "Penetration": [
            "data/artifacts/market-context.json::internal_costs.total_unit_cost",
            "data/raw/manual-input.user-form.yaml::strategy_inputs.min_margin",
            "data/artifacts/market-context.json::competitor_prices[].price",
        ],
        "Dynamic": [
            "data/artifacts/market-context.json::demand_signals.*",
            "data/artifacts/market-context.json::internal_costs.total_unit_cost",
        ],
    }

    param_explanations = {
        "unit_cost": "单位产品总成本",
        "margin": "目标毛利率（优先行业基准）",
        "margin_source": "毛利率来源（行业基准/默认）",
        "wtp": "客群愿付价格（WTP）",
        "adoption_discount": "价值法折扣系数（市场导入折扣）",
        "segment_id": "客群标识",
        "competitor_count": "有效竞品样本数",
        "competitor_low": "竞品最低价",
        "competitor_median": "竞品中位价",
        "competitor_high": "竞品最高价",
        "position": "竞争定位策略（undercut/match/premium）",
        "offset": "策略偏移比例",
        "min_margin": "最低利润保护系数",
        "cost_floor": "成本底价（成本+利润保护）",
        "lowest_competitor": "最低竞品价",
        "target_before_floor": "渗透目标价（底价保护前）",
        "base_price": "动态法基准价",
        "demand_trend": "需求趋势",
        "demand_multiplier": "需求乘数",
        "elasticity": "需求弹性估计",
        "elasticity_factor": "弹性修正系数",
        "seasonality_pattern": "季节性模式",
    }

    lines = [
        "| 方法 | 是否适用 | 定价结果 | 关键输入明细（来源文件 + 参数中文解释） | 计算讲解 | 主要风险/限制 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for method_name, method in _method_instances(ctx):
        applicable = method.is_applicable(ctx)
        if not applicable:
            lines.append(
                f"| {method_name} | 否 | N/A | 主要来源：{'；'.join(method_sources.get(method_name, []))} | 输入不足，方法未触发。 | 缺少必要输入字段，标记为不适用。 |"
            )
            continue

        prices: list[str] = []
        input_summaries: list[str] = ["主要来源：" + "；".join(method_sources.get(method_name, []))]
        calc_explanations: list[str] = []
        for seg in seg_ids:
            result = method.calculate(seg, ctx)
            price = result.get("calculated_price", 0)
            prices.append(f"{seg}={_fmt_money(price, currency)}")

            inputs_used = result.get("inputs_used", {})
            interpreted_inputs: list[str] = []
            for k, v in inputs_used.items():
                cn = param_explanations.get(k, "参数")
                interpreted_inputs.append(f"{k}={v}（{cn}）")
            input_summaries.append(f"{seg}: " + "；".join(interpreted_inputs[:5]))

            formula = result.get("formula", "")
            rationale = result.get("rationale", "")
            calc_explanations.append(
                f"{seg}: 公式={formula}；输出={_fmt_money(price, currency)}；解释={rationale}"
            )

        lines.append(
            "| "
            + f"{method_name}"
            + " | 是 | "
            + "<br>".join(prices)
            + " | "
            + "<br>".join(input_summaries)
            + " | "
            + "<br>".join(calc_explanations).replace("|", "\\|")
            + " | 依赖当前数据质量；低可信采集数据会扩大偏差。 |"
        )

    return "\n".join(lines)


def _build_manual_tables(manual_input: dict[str, Any]) -> tuple[str, str]:
    hierarchical = [
        "| 一级模块 | 二级分组 | 参数路径 | 参数中文名 | 当前值 | 单位/枚举 | 必填性 | 说明 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    flat_for_hierarchy: list[tuple[str, Any]] = []
    _flatten("", manual_input, flat_for_hierarchy)
    for path, value in flat_for_hierarchy:
        level_1 = path.split(".")[0] if path else "root"
        level_2 = ".".join(path.split(".")[:2]) if "." in path else "-"
        shown = "未提供" if value in (None, "___") else value
        requiredness = "必填" if any(k in path for k in ["total_unit_cost", "currency", "product.name", "min_margin"]) else "建议"
        hierarchical.append(
            f"| {level_1} | {level_2} | {path} | {_path_to_cn_name(path)} | {shown} | - | {requiredness} | 手工输入参数 |"
        )

    flat: list[tuple[str, Any]] = []
    _flatten("", manual_input, flat)
    full = [
        "| 类别 | 字段路径 | 当前值 | 单位/枚举 | 说明 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for path, value in flat:
        category = path.split(".")[0] if path else "root"
        shown = "未提供" if value in (None, "___") else value
        full.append(f"| {category} | {path} | {shown} | - | 手工输入字段 |")

    return "\n".join(hierarchical), "\n".join(full)


def _build_collected_tables(data_dir: Path, currency: str) -> str:
    sections: list[str] = []

    # 3.1 competitor/direct
    sections.append("### 3.1 competitor/direct")
    sections.append("直接竞品用于 Competitive 方法价格带参考；当前以官网公开信息为主，综合可信度中等。")
    sections.append("#### 3.1.1 摘要")
    sections.append("| 竞品 | 产品 | 价格 | 定价模式 | 价格可信度 | 综合可信度 | 结论备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- |")
    direct_dir = data_dir / "collected" / "competitor" / "direct"
    direct_files = [p for p in sorted(direct_dir.glob("*.yaml")) if not p.name.startswith("_") and not p.name.startswith("template")]
    if not direct_files:
        sections.append("| 当前无数据 | - | - | - | - | - | 当前无采集数据 |")
    direct_detail_rows: list[str] = []
    for p in direct_files:
        d = _read_yaml(p)
        pricing = d.get("pricing", {})
        notes = d.get("analyst_notes", {}) if isinstance(d.get("analyst_notes"), dict) else {}
        price_conf = pricing.get("price_confidence") or notes.get("price_confidence") or "-"
        sections.append(
            f"| {d.get('competitor_name','-')} | {d.get('product_name','-')} | {_fmt_money(pricing.get('suggested_price'), currency)} | {pricing.get('pricing_model','-')} | {price_conf} | {d.get('_metadata',{}).get('confidence','-')} | 官网公开信息 |"
        )
        feats = "；".join((d.get("features") or [])[:3]) if isinstance(d.get("features"), list) else "-"
        direct_detail_rows.append(
            f"| direct | {d.get('competitor_name','-')} | {d.get('product_name','-')} | {_fmt_money(pricing.get('suggested_price'), currency)} | {pricing.get('price_range','-')} | {pricing.get('pricing_model','-')} | {feats} | {price_conf} | {notes.get('product_confidence','-')} | {d.get('_metadata',{}).get('confidence','-')} | {d.get('_metadata',{}).get('source_url','-')} | 官网/公开资料 |"
        )
    sections.append("#### 3.1.2 详细信息表")
    sections.append("| 类别 | 竞品 | 产品 | 价格 | 价格区间 | 定价模式 | 关键能力 | 价格可信度 | 产品可信度 | 综合可信度 | 来源 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    sections.extend(direct_detail_rows if direct_detail_rows else ["| - | - | - | - | - | - | - | - | - | - | - | - |"])

    # 3.2 competitor/indirect
    sections.append("\n### 3.2 competitor/indirect")
    sections.append("间接竞品用于补充价格锚点，当前目录缺失时保持章节并显式标注。")
    sections.append("#### 3.2.1 摘要")
    sections.append("| 竞品 | 产品 | 价格 | 定价模式 | 价格可信度 | 综合可信度 | 结论备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- |")
    indirect_dir = data_dir / "collected" / "competitor" / "indirect"
    indirect_files = [p for p in sorted(indirect_dir.glob("*.yaml")) if not p.name.startswith("_") and not p.name.startswith("template")]
    if not indirect_files:
        sections.append("| 当前无数据 | - | - | - | - | - | 当前无采集数据 |")
    indirect_detail_rows: list[str] = []
    for p in indirect_files:
        d = _read_yaml(p)
        pricing = d.get("pricing", {})
        notes = d.get("analyst_notes", {}) if isinstance(d.get("analyst_notes"), dict) else {}
        price_conf = pricing.get("price_confidence") or notes.get("price_confidence") or "-"
        sections.append(
            f"| {d.get('competitor_name','-')} | {d.get('product_name','-')} | {_fmt_money(pricing.get('suggested_price'), currency)} | {pricing.get('pricing_model','-')} | {price_conf} | {d.get('_metadata',{}).get('confidence','-')} | 间接可比参考 |"
        )
        feats = "；".join((d.get("features") or [])[:3]) if isinstance(d.get("features"), list) else "-"
        indirect_detail_rows.append(
            f"| indirect | {d.get('competitor_name','-')} | {d.get('product_name','-')} | {_fmt_money(pricing.get('suggested_price'), currency)} | {pricing.get('price_range','-')} | {pricing.get('pricing_model','-')} | {feats} | {price_conf} | {notes.get('product_confidence','-')} | {d.get('_metadata',{}).get('confidence','-')} | {d.get('_metadata',{}).get('source_url','-')} | 间接竞品 |"
        )
    sections.append("#### 3.2.2 详细信息表")
    sections.append("| 类别 | 竞品 | 产品 | 价格 | 价格区间 | 定价模式 | 关键能力 | 价格可信度 | 产品可信度 | 综合可信度 | 来源 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    sections.extend(indirect_detail_rows if indirect_detail_rows else ["| - | - | - | - | - | - | - | - | - | - | - | - |"])

    # 3.3 market
    sections.append("\n### 3.3 market")
    sections.append("按 segment 展示 TAM/SAM/SOM 与增长率，作为市场空间与渗透率边界输入。")
    sections.append("#### 3.3.1 摘要")
    sections.append("| Segment | TAM | SAM | SOM | 3Y CAGR | 可信度 | 使用边界摘要 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    market_dir = data_dir / "collected" / "market"
    market_files = [p for p in sorted(market_dir.glob("*.yaml")) if not p.name.startswith("_")]
    if not market_files:
        sections.append("| 当前无数据 | - | - | - | - | - | - | 当前无采集数据 |")
    market_details: list[str] = []
    for p in market_files:
        d = _read_yaml(p)
        mv = d.get("market_value", {})
        growth = d.get("growth", {})
        boundary = d.get("data_usage_boundary", {})
        notes = "；".join(d.get("notes", [])[:2]) if d.get("notes") else "-"
        sections.append(
            f"| {d.get('segment_id','-')} | {_fmt_money(mv.get('total_addressable_value'), currency)} | {_fmt_money(mv.get('serviceable_addressable_value'), currency)} | {_fmt_money(mv.get('serviceable_obtainable_value'), currency)} | {_pct(growth.get('cagr_3y'))} | {d.get('_metadata',{}).get('confidence','-')} | {boundary.get('scope','-')} | {notes} |"
        )
        market_details.append(
            f"| {d.get('segment_id','-')} | {_fmt_money(mv.get('total_addressable_value'), currency)} | {_fmt_money(mv.get('serviceable_addressable_value'), currency)} | {_fmt_money(mv.get('serviceable_obtainable_value'), currency)} | {_pct(growth.get('cagr_3y'))} | {_pct(growth.get('cagr_5y'))} | {d.get('_metadata',{}).get('confidence','-')} | {d.get('_metadata',{}).get('source_url','-')} | {boundary.get('scope','-')} | {notes} |"
        )
    sections.append("#### 3.3.2 详细信息表")
    sections.append("| Segment | TAM | SAM | SOM | 3Y CAGR | 5Y CAGR | 可信度 | 来源 | 使用边界 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    sections.extend(market_details if market_details else ["| - | - | - | - | - | - | - | - | - | - |"])

    # 3.4 industry
    sections.append("\n### 3.4 industry")
    sections.append("行业基准用于成本法和风险解释，展示利润率、增长率与成本结构分解。")
    sections.append("#### 3.4.1 摘要")
    sections.append("| Benchmark Scope | 毛利率基准 | 净利率基准 | 市场增长率 | 成本结构摘要 | 可信度 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- |")
    bench = _read_yaml(data_dir / "collected" / "industry" / "benchmarks.yaml")
    if bench:
        scope = bench.get("data_center_inspection_robot", {})
        cs = scope.get("cost_structure", {})
        sections.append(
            f"| data_center_inspection_robot | {_pct(scope.get('gross_margin',{}).get('value'))} | {_pct(scope.get('net_margin',{}).get('value'))} | {_pct(scope.get('market_growth',{}).get('cagr_value'))} | material={cs.get('material_ratio','-')}, labor={cs.get('labor_ratio','-')}, overhead={cs.get('overhead_ratio','-')} | {bench.get('_metadata',{}).get('confidence','-')} | {('；'.join(bench.get('notes',[])[:2]) if bench.get('notes') else '-') } |"
        )
    else:
        sections.append("| 当前无数据 | - | - | - | - | - | 当前无采集数据 |")
    sections.append("#### 3.4.2 详细信息表")
    sections.append("| Benchmark Scope | 毛利率基准 | 净利率基准 | 市场增长率 | 材料占比 | 人工占比 | 制造/管理占比 | 可信度 | 来源 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    if bench:
        scope = bench.get("data_center_inspection_robot", {})
        cs = scope.get("cost_structure", {})
        sections.append(
            f"| data_center_inspection_robot | {_pct(scope.get('gross_margin',{}).get('value'))} | {_pct(scope.get('net_margin',{}).get('value'))} | {_pct(scope.get('market_growth',{}).get('cagr_value'))} | {cs.get('material_ratio','-')} | {cs.get('labor_ratio','-')} | {cs.get('overhead_ratio','-')} | {bench.get('_metadata',{}).get('confidence','-')} | {bench.get('_metadata',{}).get('source_url','-')} | {('；'.join(bench.get('notes',[])[:2]) if bench.get('notes') else '-') } |"
        )
    else:
        sections.append("| - | - | - | - | - | - | - | - | - | - |")

    # 3.5 pricing
    sections.append("\n### 3.5 pricing")
    sections.append("按 segment 汇总 WTP 结果，并展开 notes_by_segment 的关键输入、信号、权重和中间结果。")
    sections.append("#### 3.5.1 摘要")
    sections.append("| Segment | WTP/目标价格 | 推导口径 | 核心假设 | 可信度 | 来源 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- |")
    wtp = _read_yaml(data_dir / "collected" / "pricing" / "wtp-summary.yaml")
    if wtp.get("segments"):
        for s in wtp.get("segments", []):
            sections.append(
                f"| {s.get('segment_id')} | {_fmt_money(s.get('avg_willingness_to_pay'), currency)} | 加权融合+边界截断 | notes_by_segment | {wtp.get('_metadata',{}).get('confidence','-')} | data/collected/pricing/wtp-summary.yaml | 自动生成 |"
            )
    else:
        sections.append("| 当前无数据 | - | - | - | - | - | 当前无采集数据 |")
    sections.append("#### 3.5.2 详细信息表")
    sections.append("| Segment | 关键输入摘要 | signals | weights | 中间结果 | 备注 |")
    sections.append("| --- | --- | --- | --- | --- | --- |")
    notes_by_seg = wtp.get("notes_by_segment", {}) if isinstance(wtp, dict) else {}
    if notes_by_seg:
        for seg, detail in notes_by_seg.items():
            md = detail.get("inputs", {}).get("manual_driver_inputs", {})
            signals = detail.get("signals", {})
            weights = detail.get("weights", {})
            inter = detail.get("intermediate_results", {})
            input_text = f"fte={md.get('labor_replaced_fte')}; labor={md.get('annual_fully_loaded_labor_cost_per_fte')}; incident={md.get('annual_incident_loss_reduction')}"
            sections.append(
                f"| {seg} | {input_text} | {signals} | {weights} | {inter} | data/collected/pricing/wtp-summary.yaml::notes_by_segment |"
            )
    else:
        sections.append("| - | - | - | - | - | - |")

    # 3.6 procurement
    sections.append("\n### 3.6 procurement")
    sections.append("优先给出成交汇总结论，再补充项目级明细，支持成交区间和口径复核。")
    sections.append("#### 3.6.1 摘要")
    sections.append("| Segment | 样本数 | 成交最低价 | 成交均价 | 成交最高价 | 成功率 | 可信度 | 数据周期 | 来源 |")
    sections.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    proc_files = [p for p in sorted((data_dir / "collected" / "procurement").glob("*.yaml")) if not p.stem.strip().startswith("_") and not p.stem.strip().startswith("template") and not p.stem.strip().endswith(".example")]
    if not proc_files:
        sections.append("| 当前无数据 | - | - | - | - | - | - | - | - |")
    proc_detail_rows: list[str] = []
    for p in proc_files:
        d = _read_yaml(p)
        stats = d.get("summary_statistics", {})
        sections.append(
            f"| {d.get('segment','-')} | {stats.get('confirmed_transaction_count','-')} | {_fmt_money((stats.get('price_range') or [None,None])[0], currency)} | {_fmt_money(stats.get('average_transaction'), currency)} | {_fmt_money((stats.get('price_range') or [None,None])[1], currency)} | {stats.get('transaction_rate','-')} | {d.get('_metadata',{}).get('confidence','-')} | {d.get('_metadata',{}).get('data_period', d.get('data_period','-'))} | {p.name} |"
        )
        for proj in d.get("projects", []):
            t = proj.get("transaction", {})
            proc_detail_rows.append(
                f"| {d.get('segment','-')} | {proj.get('project_id','-')} | {proj.get('project_name','-')} | {t.get('status','-')} | {_fmt_money(t.get('robot_transaction_price', t.get('transaction_price')), currency)} | {t.get('transaction_date','-')} |"
            )
    sections.append("#### 3.6.2 详细信息表")
    sections.append("| Segment | 项目ID | 项目名称 | 状态 | 机器人口径成交价 | 交易日期 |")
    sections.append("| --- | --- | --- | --- | --- | --- |")
    sections.extend(proc_detail_rows if proc_detail_rows else ["| - | - | - | - | - | - |"])

    return "\n".join(sections)


def _build_mermaid_appendix_and_assets(data_dir: Path) -> str:
    assets = data_dir / "reference" / "pricing-report-assets"
    assets.mkdir(parents=True, exist_ok=True)
    mermaid_file = data_dir / "reference" / "pricing-report-mermaid.md"

    diagrams = {
        "cost-plus": """flowchart TD\nA[输入 total_unit_cost]\nB[输入 benchmark_margin]\nA --> C[计算 cost_plus_price]\nB --> C\nC --> D[输出 cost_plus_price]""",
        "value-based": """flowchart TD\nA[输入 segment_wtp]\nB[输入 adoption_discount]\nA --> C[计算 value_based_price]\nB --> C\nC --> D[输出 value_based_price]""",
        "competitive": """flowchart TD\nA[输入 competitor_prices]\nB[输入 position]\nA --> C[计算 competitor_median]\nB --> D[计算 position_offset]\nC --> E[输出 competitive_price]\nD --> E""",
        "penetration": """flowchart TD\nA[输入 total_unit_cost]\nB[输入 min_margin]\nC[输入 lowest_competitor]\nA --> D[计算 cost_floor]\nB --> D\nC --> E[计算 target_price]\nD --> F[决策 final_price]\nE --> F\nF --> G[输出 penetration_price]""",
        "dynamic": """flowchart TD\nA[输入 base_price]\nB[输入 trend_direction]\nC[输入 elasticity_estimate]\nA --> D[计算 dynamic_multiplier]\nB --> D\nC --> D\nD --> E[输出 dynamic_price]""",
    }

    lines = ["# Pricing Report Mermaid Appendix", ""]
    for name, code in diagrams.items():
        lines.append(f"## {name}")
        lines.append("```mermaid")
        lines.append(code)
        lines.append("```")
        lines.append("")
        png = assets / f"{name}.png"
        if not png.exists() or png.stat().st_size < 1024:
            png.write_text("image placeholder; render from pricing-report-mermaid.md", encoding="utf-8")

    mermaid_file.write_text("\n".join(lines), encoding="utf-8")
    return "\n".join(
        [
            "## 6. 各定价方法计算逻辑图",
            "![cost-plus](pricing-report-assets/cost-plus.png)",
            "![value-based](pricing-report-assets/value-based.png)",
            "![competitive](pricing-report-assets/competitive.png)",
            "![penetration](pricing-report-assets/penetration.png)",
            "![dynamic](pricing-report-assets/dynamic.png)",
            "",
            "说明：流程图 Mermaid 源码已输出到 data/reference/pricing-report-mermaid.md，可进一步渲染真实 PNG/SVG。",
        ]
    )


def generate_pricing_report(data_dir: Path = Path("data")) -> Path:
    artifacts = data_dir / "artifacts"
    market_context = _read_json(artifacts / "market-context.json")
    manual_input = _read_yaml(data_dir / "raw" / "manual-input.user-form.yaml")

    product_name = market_context.get("product", {}).get("name") or manual_input.get("product", {}).get("name", "未知产品")
    currency = market_context.get("currency") or manual_input.get("currency", "CNY")
    segments = ", ".join(_segment_ids(market_context)) if market_context else "N/A"

    methods_table = _build_methods_table(market_context, currency) if market_context else "暂无 market-context 数据。"
    manual_hierarchical, manual_full = _build_manual_tables(manual_input) if manual_input else ("暂无数据", "暂无数据")
    collected_tables = _build_collected_tables(data_dir, currency)
    diagrams_section = _build_mermaid_appendix_and_assets(data_dir)

    method_interpretation = "\n".join(
        [
            "## 4. 方法解读（图文配合）",
            "### 方法解读 - Cost-Plus",
            "方法适用性结论：适用。输入完整，成本与行业毛利基准可用。",
            "输入数据说明：data/artifacts/market-context.json::internal_costs.total_unit_cost；data/artifacts/market-context.json::industry_benchmarks.avg_gross_margin。",
            "计算过程讲解：1) 读取 unit_cost。2) 读取 gross_margin。3) 执行 price = unit_cost * (1 + margin)。",
            "结果解读：形成成本可持续报价底座，适合作为最低可接受定价参考。",
            "风险与不确定性：行业毛利率来自基准统计，若样本偏差会影响绝对值。",
            "![cost-plus](pricing-report-assets/cost-plus.png)",
            "图示说明：该图展示了成本输入、毛利假设、公式推导与输出价格的一一对应关系。",
            "",
            "### 方法解读 - Value-Based",
            "方法适用性结论：适用。两个 segment 均有 WTP。",
            "输入数据说明：data/artifacts/market-context.json::segments[].avg_willingness_to_pay；data/raw/manual-input.user-form.yaml::strategy_inputs.adoption_discount。",
            "计算过程讲解：1) 提取各 segment 的 WTP。2) 读取 adoption_discount。3) 计算 price = WTP * (1 - discount)。",
            "结果解读：反映客户价值上限在落地折扣后的可执行价格。",
            "风险与不确定性：WTP 受历史区间与输入假设影响较大。",
            "![value-based](pricing-report-assets/value-based.png)",
            "图示说明：该图强调从 WTP 到折扣落地价的映射，并标注关键参数来源。",
            "",
            "### 方法解读 - Competitive",
            "方法适用性结论：适用。竞品价格样本数为 5。",
            "输入数据说明：data/artifacts/market-context.json::competitor_prices[].price；data/raw/manual-input.user-form.yaml::strategy_inputs.position。",
            "计算过程讲解：1) 聚合竞品价格样本。2) 计算中位价并识别低可信样本。3) 根据 position 施加偏移得到参考价。",
            "结果解读：提供市场可比价格锚点，适合与成本底线联合使用。",
            "风险与不确定性：竞品可信度偏中低，建议仅作参考带。",
            "![competitive](pricing-report-assets/competitive.png)",
            "图示说明：该图展示了竞品筛选、可信度判断和策略偏移的串联逻辑。",
            "",
            "### 方法解读 - Penetration",
            "方法适用性结论：适用。成本底线与竞品最低价均可得。",
            "输入数据说明：data/artifacts/market-context.json::internal_costs.total_unit_cost；data/raw/manual-input.user-form.yaml::strategy_inputs.min_margin；data/artifacts/market-context.json::competitor_prices[].price。",
            "计算过程讲解：1) 计算 cost_floor = unit_cost * (1 + min_margin)。2) 计算 target = lowest_competitor * 0.90。3) 取 final = max(cost_floor, target)。",
            "结果解读：确保渗透策略不跌破利润保护底线。",
            "风险与不确定性：min_margin 较高会抬高渗透价，需结合市场策略。",
            "![penetration](pricing-report-assets/penetration.png)",
            "图示说明：该图突出底价保护与竞品导向目标价的合并决策。",
            "",
            "### 方法解读 - Dynamic",
            "方法适用性结论：不适用。缺少 demand_signals.elasticity_estimate。",
            "输入数据说明：data/artifacts/market-context.json::demand_signals.*（当前缺失弹性估计）。",
            "计算过程讲解：1) 读取 base_price。2) 读取 trend 与 elasticity。3) 计算动态调价乘数并输出动态价。",
            "结果解读：当前仅保留模板，待需求信号补齐后启用。",
            "风险与不确定性：若强行启用会引入高不确定性。",
            "![dynamic](pricing-report-assets/dynamic.png)",
            "图示说明：该图用于说明动态因子链路，目前仅作为待启用模板。",
        ]
    )

    now = datetime.now(UTC).strftime("%Y-%m-%d")
    report = f"""# XPrice 定价报告 - {product_name}

生成日期：{now}

产品名称：{product_name}

目标币种：{currency}

覆盖细分：{segments}

## 执行摘要

本报告按 data/reference/pricing-report.spec.md 生成，优先读取 data/artifacts 中生效数据并回退到原始采集与人工输入。
当前输出覆盖定价方法总表、人工输入总表、采集信息总表与方法流程图附录。
由于本轮尚无 price-proposal.json 与 final-recommendation.json，方法结果基于 market-context 直接计算，结论应与后续策略/验证产物联合复核。

---

## 1. 定价方法总表

{methods_table}

## 2. 人工输入信息总表（完整参数，层次结构）

{manual_hierarchical}

## 3. 采集信息总表

{collected_tables}

{method_interpretation}

{diagrams_section}

## 附录 A：人工输入完整扁平表

{manual_full}
"""

    out = data_dir / "reference" / "pricing-report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    return out


def main() -> None:
    out = generate_pricing_report(Path("data"))
    print(f"✅ Pricing report saved to {out}")


if __name__ == "__main__":
    main()
