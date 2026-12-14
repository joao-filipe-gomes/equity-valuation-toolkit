"""Weighted average cost of capital."""
from __future__ import annotations


def wacc(cost_equity: float, cost_debt: float, equity: float, debt: float, tax_rate: float) -> float:
    """WACC = re * E/(E+D) + rd * D/(E+D) * (1 - t)."""
    total = equity + debt
    return cost_equity * equity / total + cost_debt * debt / total * (1 - tax_rate)


def weighted_cost_of_debt(tranches: list[tuple[float, float]]) -> float:
    """Average rate of several loans given as (amount, rate), weighted by amount."""
    total = sum(amount for amount, _ in tranches)
    return sum(amount * rate for amount, rate in tranches) / total
