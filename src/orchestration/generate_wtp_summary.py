"""Generate collected/pricing/wtp-summary.yaml from collected research inputs.

Derivation overview:
1) Collect direct competitor prices.
2) Collect procurement成交价格.
3) Compute source-level averages from available research evidence.
4) Average the researched source means into one target-customer WTP.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, UTC
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SegmentComputation:
    segment_id: str
    avg_wtp: int
    low: int
    high: int
    sample_size: int
    confidence: float
    detail: dict[str, Any]


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        v = value.strip()
        if not v or v == "___":
            return None
        try:
            return float(v)
        except ValueError:
            return None
    return None


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _direct_competitor_prices(collected_dir: Path) -> list[float]:
    prices: list[float] = []
    direct_dir = collected_dir / "competitor" / "direct"
    for yaml_file in direct_dir.glob("*.yaml"):
        if yaml_file.name.startswith("_") or yaml_file.name.startswith("template"):
            continue
        data = _load_yaml(yaml_file)
        p = _to_float(data.get("pricing", {}).get("suggested_price"))
        if p and p > 0:
            prices.append(p)
    return prices


def _direct_competitor_files(collected_dir: Path) -> list[str]:
    files: list[str] = []
    direct_dir = collected_dir / "competitor" / "direct"
    for yaml_file in sorted(direct_dir.glob("*.yaml")):
        if yaml_file.name.startswith("_") or yaml_file.name.startswith("template"):
            continue
        files.append(f"data/collected/competitor/direct/{yaml_file.name}")
    return files


def _all_procurement_prices(collected_dir: Path) -> list[float]:
    prices: list[float] = []
    proc_dir = collected_dir / "procurement"
    for yaml_file in proc_dir.glob("*.yaml"):
        stem = yaml_file.stem.strip()
        if stem.startswith("_") or stem.startswith("template") or stem.endswith(".example"):
            continue
        data = _load_yaml(yaml_file)
        for project in data.get("projects", []):
            transaction = project.get("transaction", {})
            if transaction.get("status") != "成交":
                continue
            v = _to_float(transaction.get("robot_transaction_price"))
            if v is None:
                v = _to_float(transaction.get("transaction_price"))
            if v and v > 0:
                prices.append(v)
    return prices


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def _segment_confidence(base_confidence: float | None, has_proc: bool, has_comp: bool) -> float:
    base = base_confidence or 0.60
    bonus = 0.0
    if has_proc:
        bonus += 0.08
    if has_comp:
        bonus += 0.04
    return round(min(0.95, base + bonus), 2)


def _target_profile(manual_input: dict[str, Any]) -> dict[str, Any]:
    if manual_input.get("target_customer_id"):
        return {
            "segment_id": manual_input.get("target_customer_id", "target-customer"),
            "segment_name": manual_input.get("target_customer_name", "目标客户"),
            "price_sensitivity": manual_input.get("price_sensitivity"),
            "market_size": manual_input.get("market_size"),
            "source": {
                "source_type": manual_input.get("target_customer_source_type"),
                "source_url": manual_input.get("target_customer_source_url"),
                "collected_at": manual_input.get("target_customer_source_collected_at"),
                "confidence": manual_input.get("target_customer_source_confidence"),
            },
        }

    segments = manual_input.get("segments") or []
    if segments:
        segment = segments[0]
        return {
            "segment_id": segment.get("segment_id", "target-customer"),
            "segment_name": segment.get("segment_name", "目标客户"),
            "price_sensitivity": segment.get("price_sensitivity"),
            "market_size": segment.get("market_size"),
            "source": segment.get("source", {}),
        }

    return {
        "segment_id": "target-customer",
        "segment_name": "目标客户",
        "price_sensitivity": manual_input.get("price_sensitivity"),
        "market_size": manual_input.get("market_size"),
        "source": {},
    }


def _compute_segment(
    target_profile: dict[str, Any],
    competitor_prices: list[float],
    procurement_prices: list[float],
) -> SegmentComputation | None:
    segment_id = target_profile.get("segment_id") or "target-customer"
    competitor_avg = _mean(competitor_prices)
    procurement_avg = _mean(procurement_prices)

    source_means = [v for v in [competitor_avg, procurement_avg] if v is not None]
    if not source_means:
        return None

    researched_average = sum(source_means) / len(source_means)
    observations = competitor_prices + procurement_prices
    low_bound = int(round(min(observations))) if observations else int(round(researched_average * 0.85))
    high_bound = int(round(max(observations))) if observations else int(round(researched_average * 1.15))
    avg_wtp = int(round(researched_average))
    base_confidence = _to_float(target_profile.get("source", {}).get("confidence"))
    confidence = _segment_confidence(
        base_confidence=base_confidence,
        has_proc=bool(procurement_prices),
        has_comp=bool(competitor_prices),
    )

    signal_map = {
        "competitor_avg": round(competitor_avg, 2) if competitor_avg is not None else None,
        "procurement_avg": round(procurement_avg, 2) if procurement_avg is not None else None,
    }
    weights = {k: round(1 / len(source_means), 2) for k, v in signal_map.items() if v is not None}
    weighted_terms = [
        {
            "signal": key,
            "value": value,
            "weight": weights[key],
            "weighted_value": round(value * weights[key], 2),
        }
        for key, value in signal_map.items()
        if value is not None
    ]

    detail = {
        "inputs": {
            "target_customer": {
                "segment_name": target_profile.get("segment_name"),
                "price_sensitivity": target_profile.get("price_sensitivity"),
                "market_size": target_profile.get("market_size"),
            },
            "collected_inputs": {
                "competitor_prices": [round(v, 2) for v in competitor_prices],
                "procurement_prices": [round(v, 2) for v in procurement_prices],
                "competitor_avg": round(competitor_avg, 2) if competitor_avg is not None else None,
                "procurement_avg": round(procurement_avg, 2) if procurement_avg is not None else None,
            },
        },
        "formula": {
            "researched_average": "average(all available researched source means)",
            "source_mean": "sum(source_prices) / count(source_prices)",
        },
        "signals": signal_map,
        "weights": weights,
        "weighted_terms": weighted_terms,
        "intermediate_results": {
            "researched_source_count": len(source_means),
            "blended_before_rounding": round(researched_average, 2),
            "blended_after_rounding": avg_wtp,
        },
        "bounds": {
            "applied": True,
            "low": low_bound,
            "high": high_bound,
        },
        "data_used": {
            "manual": [
                "target_customer_id",
                "target_customer_name",
                "price_sensitivity",
            ],
            "collected": [
                "competitor/direct/*::pricing.suggested_price",
                "procurement/*-projects.yaml::transaction.robot_transaction_price",
            ],
        },
    }

    return SegmentComputation(
        segment_id=segment_id,
        avg_wtp=avg_wtp,
        low=low_bound,
        high=high_bound,
        sample_size=len(observations),
        confidence=confidence,
        detail=detail,
    )


def generate_wtp_summary(data_dir: Path = Path("data")) -> dict[str, Any]:
    manual_input = _load_yaml(data_dir / "raw" / "manual-input.user-form.yaml")
    collected_dir = data_dir / "collected"

    competitor_prices = _direct_competitor_prices(collected_dir)
    competitor_files = _direct_competitor_files(collected_dir)
    procurement_prices = _all_procurement_prices(collected_dir)
    target_profile = _target_profile(manual_input)

    comp = _compute_segment(
        target_profile=target_profile,
        competitor_prices=competitor_prices,
        procurement_prices=procurement_prices,
    )
    computed = [comp] if comp else []

    if not computed:
        raise ValueError("No segment could be computed from current manual/collected inputs.")

    summary = {
        "_metadata": {
            "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "generated_by": "wtp-generator",
            "confidence": round(sum(s.confidence for s in computed) / len(computed), 2),
        },
        "segments": [
            {
                "segment_id": s.segment_id,
                "avg_willingness_to_pay": s.avg_wtp,
                "price_range": {"low": s.low, "high": s.high},
                "sample_size": s.sample_size,
            }
            for s in computed
        ],
        "notes": [
            "auto-generated from collected research sources",
            "single target customer WTP is averaged across available researched references",
            "details moved to notes_by_segment for report-friendly rendering",
        ],
        "notes_by_segment": {
            s.segment_id: s.detail for s in computed
        },
        "source_manifest": {
            "manual": "data/raw/manual-input.user-form.yaml",
            "collected_competitor": competitor_files,
            "collected_procurement": "data/collected/procurement/*-projects.yaml",
        },
    }
    return summary


def main() -> None:
    data_dir = Path("data")
    output = data_dir / "collected" / "pricing" / "wtp-summary.yaml"
    output.parent.mkdir(parents=True, exist_ok=True)

    summary = generate_wtp_summary(data_dir=data_dir)
    with output.open("w", encoding="utf-8") as f:
        yaml.safe_dump(summary, f, allow_unicode=True, sort_keys=False)

    print(f"Generated {output}")


if __name__ == "__main__":
    main()
