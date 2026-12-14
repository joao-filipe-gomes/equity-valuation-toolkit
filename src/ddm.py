"""Dividend discount model."""
from __future__ import annotations

from dcf import present_value_with_terminal


def dps(dividends: float, shares: float) -> float:
    return dividends / shares


def eps(net_income: float, shares: float) -> float:
    return net_income / shares


def payout_ratio(dividends: float, net_income: float) -> float:
    return dividends / net_income


def price_constant_dividend(d1: float, r: float) -> float:
    """P0 = D1 / r (dividends constant forever)."""
    return d1 / r


def price_growing_dividend(d1: float, r: float, g: float) -> float:
    """P0 = D1 / (r - g). Not defined if g >= r (the model would give a negative price)."""
    if r <= g:
        raise ValueError("Growth must be below the required return")
    return d1 / (r - g)


def price_from_dividends(dividends: list[float], r: float, g: float | None = None) -> float:
    """Price from explicit dividends; the last one starts constant growth g if g is given."""
    return present_value_with_terminal(dividends, r, g)


def implied_eps_without_growth(price: float, r: float) -> float:
    """EPS that a share with no growth (g = 0, 100% payout) would need to be worth ``price``: P * r."""
    return price * r


def pvgo(price: float, eps_next_year: float, r: float) -> float:
    """Present value of growth opportunities = price - EPS / r."""
    return price - eps_next_year / r
