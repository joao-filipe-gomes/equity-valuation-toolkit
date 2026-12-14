"""Valuation by market multiples of a peer group."""
from __future__ import annotations

import statistics


def peer_average(values: list[float | None], exclude: tuple[int, ...] = ()) -> float:
    """Average of a peer multiple, skipping missing values (None) and the positions in ``exclude``."""
    kept = [v for i, v in enumerate(values) if v is not None and i not in exclude]
    return statistics.fmean(kept)


def outlier_positions(values: list[float | None], n_std: float = 1.0) -> list[int]:
    """Positions of values further than ``n_std`` standard deviations from the mean (candidates to exclude)."""
    present = [(i, v) for i, v in enumerate(values) if v is not None]
    mean = statistics.fmean(v for _, v in present)
    sd = statistics.stdev(v for _, v in present)
    return [i for i, v in present if abs(v - mean) > n_std * sd]


def equity_from_per(per: float, net_income: float) -> float:
    return per * net_income


def equity_from_pbv(pbv: float, book_equity: float) -> float:
    return pbv * book_equity


def ev_from_multiple(multiple: float, metric: float) -> float:
    """Enterprise value from EV/EBITDA, EV/Sales, EV/FCFF... times the target's metric."""
    return multiple * metric


def equity_from_ev(ev: float, extra_assets: float, debt: float) -> float:
    return ev + extra_assets - debt
