"""Economic value added (EVA), market value added (MVA) and ROIC."""
from __future__ import annotations

from dcf import present_value_with_terminal


def invested_capital(equity: float, debt: float, extra_assets_book: float = 0.0) -> float:
    """IC = equity + debt - non-operating assets (at book value)."""
    return equity + debt - extra_assets_book


def roic(noplat: float, ic: float) -> float:
    return noplat / ic


def eva(noplat: float, wacc: float, ic: float) -> float:
    """EVA = NOPLAT - WACC * IC  (equivalently (ROIC - WACC) * IC)."""
    return noplat - wacc * ic


def mva(evas: list[float], wacc: float, growth: float | None = None) -> float:
    """MVA = present value of the EVAs; the last one starts constant growth if ``growth`` is given."""
    return present_value_with_terminal(evas, wacc, growth)


def equity_value_from_eva(book_equity: float, mva_value: float, extra_assets: float) -> float:
    """Equity value = book value of equity + MVA + extra-operating assets."""
    return book_equity + mva_value + extra_assets
