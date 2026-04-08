"""Data normalization utilities — currency, tax, time granularity, and SKU mapping."""

from __future__ import annotations

from typing import Any


def normalize_currency(
    value: float, from_currency: str, to_currency: str, rates: dict[str, float]
) -> float:
    """Convert *value* from one currency to another using the provided rate table.

    ``rates`` maps ISO currency codes to their value relative to a common base (e.g. USD).
    """
    if from_currency == to_currency:
        return value
    from_rate = rates.get(from_currency)
    to_rate = rates.get(to_currency)
    if from_rate is None or to_rate is None:
        raise ValueError(f"Missing rate for {from_currency} or {to_currency}")
    return round(value * (to_rate / from_rate), 2)


def normalize_tax(price: float, *, includes_tax: bool, tax_rate: float, target_pretax: bool = True) -> float:
    """Normalize a price to pre-tax or post-tax consistently."""
    if includes_tax and target_pretax:
        return round(price / (1 + tax_rate), 2)
    if not includes_tax and not target_pretax:
        return round(price * (1 + tax_rate), 2)
    return price


def normalize_time_granularity(value: float, from_period: str, to_period: str) -> float:
    """Scale a value between time periods (monthly ↔ quarterly ↔ yearly)."""
    multipliers = {"monthly": 1, "quarterly": 3, "yearly": 12}
    from_m = multipliers.get(from_period)
    to_m = multipliers.get(to_period)
    if from_m is None or to_m is None:
        raise ValueError(f"Unknown period: {from_period} or {to_period}")
    return round(value * (to_m / from_m), 2)


def map_competitor_sku(raw_name: str, mapping: dict[str, str]) -> str:
    """Map a competitor product name to internal taxonomy using the provided mapping dict."""
    normalized = raw_name.strip().lower()
    for pattern, canonical in mapping.items():
        if pattern.lower() in normalized:
            return canonical
    return raw_name  # return original if no mapping found
