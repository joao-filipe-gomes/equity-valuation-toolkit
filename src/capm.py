"""CAPM and betas (levered, unlevered, debt)."""
from __future__ import annotations


def cost_of_equity(rf: float, beta: float, mrp: float, crp: float = 0.0) -> float:
    """re = rf + beta * MRP + CRP (CRP = country risk premium; rf + CRP is the local risk-free rate)."""
    return rf + beta * mrp + crp


def debt_beta(rd: float, rf_plus_crp: float, mrp: float) -> float:
    """Bd = (rd - (rf + CRP)) / MRP."""
    return (rd - rf_plus_crp) / mrp


def levered_beta(bu: float, bd: float, debt_to_equity: float, tax_rate: float) -> float:
    """BL = BU + (BU - BD) * D/E * (1 - t)."""
    return bu + (bu - bd) * debt_to_equity * (1 - tax_rate)


def unlevered_beta(bl: float, bd: float, debt_to_equity: float, tax_rate: float) -> float:
    """BU = (BL + BD * D/E * (1 - t)) / (1 + D/E * (1 - t))."""
    k = debt_to_equity * (1 - tax_rate)
    return (bl + bd * k) / (1 + k)
