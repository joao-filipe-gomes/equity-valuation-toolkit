<img src="assets/banner.png" alt="Equity Valuation Toolkit" width="100%">

Small Python library with the company-valuation methods from a postgraduate course on business analysis and valuation, which I first built as an Excel formula sheet with worked cases: dividend discount model, CAPM and betas, WACC, FCFF and FCFE, multiples, EVA/MVA and sum-of-the-parts.

> **What this shows:** The full valuation toolbox (DDM, CAPM, WACC, DCF, EVA, multiples, sum of the parts) in small tested modules, matching the spreadsheet cases they came from to eight digits.

![Equity value by method](docs/methods.png)

The company and every number in this repository are **fictional** (Northwind Packaging). The chart is an illustration: the methods give different values because each one rests on different assumptions, which is the reason to compare them.

## Modules

| Module | Functions | Method |
|---|---|---|
| `ddm.py` | `price_constant_dividend`, `price_growing_dividend`, `price_from_dividends`, `pvgo` | `P0 = D1/r`, `P0 = D1/(r-g)`, explicit dividends followed by a growing perpetuity, and the value of growth opportunities |
| `capm.py` | `cost_of_equity`, `levered_beta`, `unlevered_beta`, `debt_beta` | `re = rf + beta x MRP + CRP`; betas relevered with the company's D/E and tax rate |
| `wacc.py` | `wacc`, `weighted_cost_of_debt` | `re x E/(E+D) + rd x D/(E+D) x (1-t)`; average rate of several loans |
| `dcf.py` | `fcff`, `fcfe`, `present_value_with_terminal`, `adjusted_extra_asset`, `equity_value`, `debt_growth_adjustment` | Free cash flows, enterprise value, and the bridge to equity: `EV + non-operating assets - debt` |
| `eva.py` | `invested_capital`, `eva`, `roic`, `mva`, `equity_value_from_eva` | `EVA = NOPLAT - WACC x IC`; equity value = book equity + MVA + non-operating assets |
| `multiples.py` | `peer_average`, `outlier_positions`, `equity_from_per`, `ev_from_multiple`, `equity_from_ev` | Peer-group averages (with outlier exclusion) applied to the target |
| `sotp.py` | `allocate`, `adjusted_ebitda`, `sotp_ev` | Central costs allocated by revenue share, a multiple per unit, and the sum of the parts against one average multiple |

### Conventions kept from the course

- **Terminal value.** In a list of flows `[F1, ..., Fn]`, `Fn` is the first year of constant growth. Years 1 to n-1 are discounted one by one and `Fn / (r - g)` is discounted n-1 periods. The year-n flow must already include the growth (for instance capex = depreciation x (1 + g)).
- **Non-operating assets** are valued net of the tax on the gain: `MV - (MV - BV) x t`.
- **Debt** in the bridge excludes working-capital items such as supplier credit.
- **Debt growth in the FCFE terminal year**: the debt change consistent with growth g is `d = debt x g / (1 + g)`; it replaces the actual change in the terminal flow, and the difference is valued as a one-off cash flow.
- A discount rate at or below the growth rate raises an error, because the perpetuity has no meaning.

## Run it

```bash
pip install -r requirements.txt
python src/run.py --chart docs/methods.png
pytest
```

## How it was checked

The module logic was checked against the worked cases in my Excel sheet (FCFF and FCFE cases with terminal values and non-operating assets, beta unlevering and relevering, WACC, EVA, multiples, sum-of-the-parts, dividend models): the Python results match the spreadsheet to at least 8 significant digits. The tests in `tests/` use fictional numbers with hand-calculated results, plus identities such as unlever-then-relever returning the original beta, FCFE equal to FCFF when there is no debt, and a single-flow perpetuity equal to `F / (r - g)`.

## Limits

- Annual periods, deterministic forecasts, one growth rate in the terminal value.
- No scenario analysis or sensitivity tables, and no market data: betas, rates and multiples are inputs.
- Outlier exclusion is left to you (`outlier_positions` only flags candidates).
- A teaching-level tool, not investment advice.
