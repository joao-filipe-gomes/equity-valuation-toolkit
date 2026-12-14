import sys, pathlib
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from dcf import (adjusted_extra_asset, debt_growth_adjustment, equity_value, fcfe, fcff, noplat,
                 present_value_with_terminal)
from ddm import (implied_eps_without_growth, payout_ratio, price_constant_dividend, price_from_dividends,
                 price_growing_dividend, pvgo)
from capm import cost_of_equity, debt_beta, levered_beta, unlevered_beta
from wacc import wacc, weighted_cost_of_debt
from eva import equity_value_from_eva, eva, invested_capital, mva, roic
from multiples import equity_from_ev, equity_from_per, ev_from_multiple, outlier_positions, peer_average
from sotp import adjusted_ebitda, allocate, sotp_ev


# --- DCF ---
def test_pv_with_terminal_matches_hand_calculation():
    r, g = 0.09, 0.02
    expected = 100 / 1.09 + 110 / 1.09 ** 2 + (120 / (r - g)) / 1.09 ** 2
    assert present_value_with_terminal([100, 110, 120], r, g) == pytest.approx(expected)


def test_pv_without_growth_is_plain_discounting():
    assert present_value_with_terminal([100, 100], 0.1) == pytest.approx(100 / 1.1 + 100 / 1.21)


def test_growth_not_below_rate_is_rejected():
    with pytest.raises(ValueError):
        present_value_with_terminal([1, 2, 3], 0.05, 0.05)


def test_single_flow_perpetuity():
    assert present_value_with_terminal([50], 0.10, 0.02) == pytest.approx(50 / 0.08)


def test_fcff_and_fcfe_by_hand():
    assert noplat(150, 0.25) == pytest.approx(112.5)
    assert fcff(200, 50, 0.25, 10, 30) == pytest.approx(112.5 + 50 - 10 - 30)
    assert fcfe(200, 50, 20, 0.25, 10, 30, 15) == pytest.approx(97.5 + 50 - 10 - 30 + 15)


def test_fcfe_equals_fcff_when_no_debt():
    assert fcfe(200, 50, 0, 0.25, 10, 30, 0) == pytest.approx(fcff(200, 50, 0.25, 10, 30))


def test_extra_asset_tax_adjustment():
    assert adjusted_extra_asset(100, 60, 0.25) == pytest.approx(90)
    assert adjusted_extra_asset(50, 80, 0.25) == pytest.approx(57.5)   # loss gives a tax credit


def test_equity_value_bridge():
    assert equity_value(1000, 90, 400) == pytest.approx(690)


def test_debt_growth_adjustment():
    a = debt_growth_adjustment(1000, 90, 0.03)
    assert a["consistent_debt_change"] == pytest.approx(1000 * 0.03 / 1.03)
    assert a["one_off_cash_flow"] == pytest.approx(90 - 1000 * 0.03 / 1.03)


# --- DDM ---
def test_dividend_models():
    assert price_constant_dividend(5, 0.10) == pytest.approx(50)
    assert price_growing_dividend(5, 0.10, 0.04) == pytest.approx(5 / 0.06)
    with pytest.raises(ValueError):
        price_growing_dividend(5, 0.04, 0.05)
    assert payout_ratio(30, 50) == pytest.approx(0.6)


def test_price_from_dividends_with_growth_phase():
    r, g = 0.11, 0.03
    expected = 2 / 1.11 + 2.2 / 1.11 ** 2 + (2.3 / (r - g)) / 1.11 ** 2
    assert price_from_dividends([2, 2.2, 2.3], r, g) == pytest.approx(expected)


def test_pvgo_is_zero_for_a_no_growth_share():
    p = price_constant_dividend(4, 0.08)
    assert pvgo(p, 4, 0.08) == pytest.approx(0)
    assert implied_eps_without_growth(p, 0.08) == pytest.approx(4)


# --- CAPM, betas, WACC ---
def test_capm_with_country_risk():
    assert cost_of_equity(0.02, 1.2, 0.05, 0.01) == pytest.approx(0.02 + 0.06 + 0.01)


def test_unlever_then_relever_round_trip():
    bu = unlevered_beta(1.3, 0.1, 0.6, 0.25)
    assert levered_beta(bu, 0.1, 0.6, 0.25) == pytest.approx(1.3)
    assert bu < 1.3


def test_beta_ordering_levered_above_unlevered_above_debt():
    bd = debt_beta(0.045, 0.02, 0.06)
    bu = 1.0
    bl = levered_beta(bu, bd, 0.5, 0.25)
    assert bl > bu > bd


def test_wacc_and_debt_cost():
    assert wacc(0.10, 0.05, 600, 400, 0.25) == pytest.approx(0.06 + 0.05 * 0.4 * 0.75)
    assert weighted_cost_of_debt([(100, 0.04), (300, 0.06)]) == pytest.approx(0.055)


# --- EVA ---
def test_eva_two_ways_agree():
    ic = invested_capital(400, 300, 50)
    n, w = 60.0, 0.07
    assert ic == pytest.approx(650)
    assert eva(n, w, ic) == pytest.approx((roic(n, ic) - w) * ic)


def test_mva_and_equity_from_eva():
    m = mva([5, 6, 6.3], 0.08, 0.03)
    # explicit hand calculation
    expected = 5 / 1.08 + 6 / 1.08 ** 2 + (6.3 / 0.05) / 1.08 ** 2
    assert m == pytest.approx(expected)
    assert equity_value_from_eva(400, m, 30) == pytest.approx(400 + m + 30)


# --- multiples and SOTP ---
def test_peer_average_skips_missing_and_excluded():
    assert peer_average([10, None, 12, 14]) == pytest.approx(12)
    assert peer_average([10, None, 12, 14], exclude=(3,)) == pytest.approx(11)


def test_outlier_detection():
    assert outlier_positions([10, 11, 10, 12, 40], n_std=1.5) == [4]


def test_multiple_valuations():
    assert equity_from_per(15, 20) == pytest.approx(300)
    assert equity_from_ev(ev_from_multiple(7, 100), 40, 250) == pytest.approx(490)


def test_allocate_sums_to_total():
    a = allocate(60, {"x": 1, "y": 2, "z": 3})
    assert sum(a.values()) == pytest.approx(60) and a["z"] == pytest.approx(30)


def test_sotp():
    adj = adjusted_ebitda({"A": 50, "B": 70}, 30, {"A": 200, "B": 400})
    assert adj == {"A": pytest.approx(40), "B": pytest.approx(50)}
    s = sotp_ev(adj, {"A": 6.0, "B": 8.0})
    assert s["by_unit"]["A"] == pytest.approx(240) and s["sum_of_parts"] == pytest.approx(640)
    assert s["single_average_multiple"] == pytest.approx(7.0 * 90)
