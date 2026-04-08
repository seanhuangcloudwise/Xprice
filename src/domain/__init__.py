"""Domain pricing engines — deterministic calculators for five methodologies + scoring."""

from src.domain.cost_plus import CostPlusPricing
from src.domain.value_based import ValueBasedPricing
from src.domain.competitive import CompetitivePricing
from src.domain.penetration import PenetrationPricing
from src.domain.dynamic_pricing import DynamicPricing
from src.domain.scoring import score_proposal, aggregate_methods

ALL_METHODS = [CostPlusPricing, ValueBasedPricing, CompetitivePricing, PenetrationPricing, DynamicPricing]

__all__ = [
    "CostPlusPricing", "ValueBasedPricing", "CompetitivePricing",
    "PenetrationPricing", "DynamicPricing",
    "score_proposal", "aggregate_methods", "ALL_METHODS",
]
