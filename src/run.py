"""Valuation of a fictional company with every method: python src/run.py [--chart docs/methods.png]

Northwind Packaging (fictional), EUR million, 3 forecast years; year 3 is the first year of
constant growth g.
"""
import argparse

from capm import cost_of_equity, debt_beta, levered_beta, unlevered_beta
from dcf import adjusted_extra_asset, debt_growth_adjustment, equity_value, fcfe, fcff, noplat, present_value_with_terminal
from ddm import price_from_dividends
from eva import equity_value_from_eva, eva, invested_capital, mva, roic
from multiples import equity_from_ev, equity_from_per, ev_from_multiple, peer_average
from sotp import adjusted_ebitda, sotp_ev
from wacc import wacc

G, TAX = 0.02, 0.25
RF_CRP, MRP, RD = 0.030, 0.055, 0.040
DEBT, BOOK_EQUITY, MARKET_EQUITY = 300.0, 420.0, 600.0


def main() -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chart", default=None)
    a = ap.parse_args()

    # cost of capital: peer beta (1.15 at D/E 0.40) unlevered, then relevered at the company's D/E
    bd = debt_beta(RD, RF_CRP, MRP)
    bu = unlevered_beta(1.15, bd, 0.40, TAX)
    bl = levered_beta(bu, bd, DEBT / MARKET_EQUITY, TAX)
    re = cost_of_equity(RF_CRP, bl, MRP)
    w = wacc(re, RD, MARKET_EQUITY, DEBT, TAX)
    print(f"Peer beta unlevered {bu:.3f} -> company levered beta {bl:.3f} | re {re:.2%} | WACC {w:.2%}")

    # forecasts (year 3 = first year of constant growth)
    ebitda = [120.0, 130.0, 130.0 * (1 + G)]
    dep = [40.0, 42.0, 42.0 * (1 + G)]
    d_wc = [6.0, 7.0, 7.0 * (1 + G)]
    capex = [45.0, 45.0, dep[2] * (1 + G)]          # capex = depreciation * (1 + g) in the growth year

    extra = adjusted_extra_asset(60, 40, TAX) + 20   # a stake worth 60 (book 40) plus 20 in deposits
    flows = [fcff(ebitda[i], dep[i], TAX, d_wc[i], capex[i]) for i in range(3)]
    ev = present_value_with_terminal(flows, w, G)
    eqv_fcff = equity_value(ev, extra, DEBT)

    interest = DEBT * RD
    adj = debt_growth_adjustment(DEBT, 12.0, G)
    flows_e = [fcfe(ebitda[0], dep[0], interest, TAX, d_wc[0], capex[0], 10.0),
               fcfe(ebitda[1], dep[1], interest, TAX, d_wc[1], capex[1], 8.0),
               fcfe(ebitda[2], dep[2], interest, TAX, d_wc[2], capex[2], adj["consistent_debt_change"])]
    eqv_fcfe = present_value_with_terminal(flows_e, re, G) + adj["one_off_cash_flow"] / (1 + re) ** 3 + extra

    net_income = [(ebitda[i] - dep[i] - interest) * (1 - TAX) for i in range(3)]
    price = price_from_dividends([0.6 * n for n in net_income], re, G)
    eqv_ddm = price + extra

    ic = [invested_capital(BOOK_EQUITY, DEBT, 60.0)]
    ic += [ic[0] * 1.03, ic[0] * 1.03 ** 2]
    evas = [eva(noplat(ebitda[i] - dep[i], TAX), w, ic[i]) for i in range(3)]
    eqv_eva = equity_value_from_eva(BOOK_EQUITY, mva(evas, w, G), extra)

    ev_mult = ev_from_multiple(peer_average([6.5, 7.1, 5.9, 6.8]), ebitda[0])
    eqv_ev_ebitda = equity_from_ev(ev_mult, extra, DEBT)
    eqv_per = equity_from_per(peer_average([13.0, 15.0, 12.0, 14.5]), net_income[0]) + extra

    results = {
        "FCFF (DCF)": eqv_fcff, "FCFE (DCF)": eqv_fcfe, "Dividends (DDM)": eqv_ddm,
        "EVA": eqv_eva, "EV/EBITDA": eqv_ev_ebitda, "P/E": eqv_per,
    }
    print("\nEquity value by method (EUR million):")
    for k, v in results.items():
        print(f"  {k:<18}{v:>9.1f}")

    adj_e = adjusted_ebitda({"Packaging": 85.0, "Logistics": 40.0}, 5.0, {"Packaging": 420.0, "Logistics": 180.0})
    s = sotp_ev(adj_e, {"Packaging": 6.5, "Logistics": 5.5})
    print(f"\nSOTP: EV by unit {({k: round(v, 1) for k, v in s['by_unit'].items()})}, sum {s['sum_of_parts']:.1f}")

    if a.chart:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(8, 4))
        names, vals = list(results), list(results.values())
        ax.barh(names[::-1], vals[::-1], color="#005966")
        for i, v in enumerate(vals[::-1]):
            ax.text(v + 5, i, f"{v:,.0f}", va="center", fontsize=8)
        ax.set_xlabel("Equity value (EUR million)")
        ax.set_title("Fictional company: equity value by method")
        ax.grid(axis="x", alpha=0.25)
        fig.tight_layout()
        fig.savefig(a.chart, dpi=130)
    return results


if __name__ == "__main__":
    main()
