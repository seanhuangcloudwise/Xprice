"""Scoring engine — multi-objective evaluation and hybrid method aggregation."""

from __future__ import annotations

from typing import Any


def score_proposal(
    segment_id: str,
    method_results: dict[str, dict[str, Any]],
    market_context: dict[str, Any],
) -> dict[str, float]:
    """Score a segment's methodology results on four dimensions (0–100 each).

    Returns {"profit": ..., "competitiveness": ..., "acceptability": ..., "risk": ...}.
    """
    unit_cost = market_context.get("internal_costs", {}).get("total_unit_cost", 0)
    comp_prices = [c.get("price", 0) for c in market_context.get("competitor_prices", []) if c.get("price", 0) > 0]
    comp_median = sorted(comp_prices)[len(comp_prices) // 2] if comp_prices else 0

    # Find the recommended price (average of all method prices for now)
    prices = [r["calculated_price"] for r in method_results.values() if r.get("calculated_price", 0) > 0]
    if not prices:
        return {"profit": 0, "competitiveness": 0, "acceptability": 0, "risk": 100}

    avg_price = sum(prices) / len(prices)

    # Profit score: how much margin above cost
    profit = 0.0
    if unit_cost > 0:
        margin = (avg_price - unit_cost) / unit_cost
        profit = min(100, max(0, margin * 200))  # 50% margin → 100

    # Competitiveness: how close to competitor median (100 = at median)
    competitiveness = 50.0
    if comp_median > 0:
        ratio = avg_price / comp_median
        competitiveness = max(0, min(100, 100 - abs(1 - ratio) * 200))

    # Acceptability: inverse of distance from WTP
    segments = market_context.get("segments", [])
    wtp = 0
    for s in segments:
        if s.get("segment_id") == segment_id:
            wtp = s.get("avg_willingness_to_pay", 0)
            break
    acceptability = 50.0
    if wtp > 0:
        ratio = avg_price / wtp
        acceptability = max(0, min(100, 100 - abs(1 - ratio) * 150))

    # Risk: higher if methods disagree widely
    risk = 0.0
    if len(prices) >= 2:
        spread = max(prices) - min(prices)
        mid = sum(prices) / len(prices)
        if mid > 0:
            risk = min(100, (spread / mid) * 200)

    return {
        "profit": round(profit, 1),
        "competitiveness": round(competitiveness, 1),
        "acceptability": round(acceptability, 1),
        "risk": round(risk, 1),
    }


def aggregate_methods(
    method_results: dict[str, dict[str, Any]],
    scores: dict[str, float],
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Compute the recommended price and price band from multiple methodology results.

    *weights* keys: profit, competitiveness, acceptability, risk (risk is inverted).
    """
    w = weights or {"profit": 0.30, "competitiveness": 0.25, "acceptability": 0.25, "risk": 0.20}

    prices = [r["calculated_price"] for r in method_results.values() if r.get("calculated_price", 0) > 0]
    if not prices:
        return {"recommended_price": 0, "price_band": {"floor": 0, "baseline": 0, "ceiling": 0}}

    prices_sorted = sorted(prices)

    # Weighted score determines how aggressive to position within the band
    composite = (
        scores.get("profit", 50) * w.get("profit", 0.25)
        + scores.get("competitiveness", 50) * w.get("competitiveness", 0.25)
        + scores.get("acceptability", 50) * w.get("acceptability", 0.25)
        + (100 - scores.get("risk", 50)) * w.get("risk", 0.25)
    )
    # Normalize composite to 0–1 → position between floor and ceiling
    position = composite / 100.0

    floor = prices_sorted[0]
    ceiling = prices_sorted[-1]
    baseline = round(floor + (ceiling - floor) * position, 2)

    return {
        "recommended_price": baseline,
        "price_band": {"floor": floor, "baseline": baseline, "ceiling": ceiling},
        "composite_score": round(composite, 1),
        "weights_used": w,
    }
