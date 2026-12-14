"""Discounted cash flows: FCFF, FCFE, enterprise value and equity value.

Sign convention in this module: depreciation, increases in working capital and net capex are
passed as POSITIVE amounts (cash outflows or non-cash charges); the functions subtract them.

Terminal value convention (as in the course): a list of flows [F1, ..., Fn] where Fn is the FIRST
year of constant growth g. Years 1..n-1 are discounted one by one, and Fn / (r - g) is discounted
n-1 periods. The year-n flow must therefore already include the growth (for example
capex = depreciation * (1 + g) in that year).
"""
from __future__ import annotations


def present_value_with_terminal(flows: list[float], rate: float, growth: float | None = None) -> float:
    """PV of flows; if ``growth`` is given, the last flow starts a perpetuity growing at that rate."""
    if growth is None:
        return sum(f / (1 + rate) ** t for t, f in enumerate(flows, start=1))
    if rate <= growth:
        raise ValueError("The discount rate must be above the growth rate, otherwise the perpetuity has no value")
    n = len(flows)
    pv = sum(f / (1 + rate) ** t for t, f in enumerate(flows[:-1], start=1))
    return pv + flows[-1] / (rate - growth) / (1 + rate) ** (n - 1)


def noplat(ebit: float, tax_rate: float) -> float:
    """Operating profit after tax, as if the firm had no debt."""
    return ebit * (1 - tax_rate)


def fcff(ebitda: float, depreciation: float, tax_rate: float, increase_in_wc: float, net_capex: float) -> float:
    """Free cash flow to the firm = NOPLAT + depreciation - increase in WC - net capex."""
    return noplat(ebitda - depreciation, tax_rate) + depreciation - increase_in_wc - net_capex


def fcfe(ebitda: float, depreciation: float, interest: float, tax_rate: float, increase_in_wc: float,
         net_capex: float, net_borrowing: float) -> float:
    """Free cash flow to equity = net income + depreciation - increase in WC - net capex + net borrowing."""
    net_income = (ebitda - depreciation - interest) * (1 - tax_rate)
    return net_income + depreciation - increase_in_wc - net_capex + net_borrowing


def adjusted_extra_asset(market_value: float, book_value: float, tax_rate: float) -> float:
    """Non-operating asset valued net of the tax on the capital gain: MV - (MV - BV) * t."""
    return market_value - (market_value - book_value) * tax_rate


def equity_value(enterprise_value: float, extra_assets: float, debt: float) -> float:
    """Equity value = EV + extra-operating assets - debt (debt excludes working-capital items)."""
    return enterprise_value + extra_assets - debt


def debt_growth_adjustment(debt_year_n: float, actual_debt_change_n: float, growth: float) -> dict:
    """FCFE with debt that grows at g in the terminal year.

    The debt change that is consistent with constant growth is d = debt_n * g / (1 + g). The terminal
    FCFE uses d in place of the actual change, and the difference (actual - d) is a one-off cash flow
    received in year n, valued separately.
    """
    consistent = debt_year_n * (1 + growth) - debt_year_n
    consistent /= 1 + growth
    return {"consistent_debt_change": consistent, "one_off_cash_flow": actual_debt_change_n - consistent}
