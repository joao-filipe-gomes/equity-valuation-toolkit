"""Sum-of-the-parts (SOTP) valuation of a group with several business units."""
from __future__ import annotations


def allocate(total: float, weights: dict[str, float]) -> dict[str, float]:
    """Split ``total`` between units in proportion to ``weights`` (revenues, depreciation...)."""
    s = sum(weights.values())
    return {k: total * w / s for k, w in weights.items()}


def adjusted_ebitda(unit_ebitda: dict[str, float], central_costs: float, revenues: dict[str, float]) -> dict[str, float]:
    """Unit EBITDA after allocating the central costs in proportion to revenues."""
    shares = allocate(central_costs, revenues)
    return {k: unit_ebitda[k] - shares[k] for k in unit_ebitda}


def sotp_ev(unit_metric: dict[str, float], unit_multiple: dict[str, float]) -> dict:
    """EV of each unit (multiple x metric), their sum, and the EV using the average multiple on the total."""
    by_unit = {k: unit_multiple[k] * unit_metric[k] for k in unit_metric}
    avg_multiple = sum(unit_multiple[k] for k in unit_metric) / len(unit_metric)
    return {
        "by_unit": by_unit,
        "sum_of_parts": sum(by_unit.values()),
        "single_average_multiple": avg_multiple * sum(unit_metric.values()),
    }
