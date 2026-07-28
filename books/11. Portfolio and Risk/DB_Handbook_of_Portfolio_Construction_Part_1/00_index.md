# DB Handbook of Portfolio Construction (Part 1)

**PDF:** `DB Handbook of Portfolio Construction  Part 1.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Performance measurement | `01_Performance_Measurement.ipynb` | Vision trades / multi-asset 1m |
| InvVol / risk parity / GMV | `02_InvVol_RiskParity_GMV.ipynb` | Vision trades / multi-asset 1m |
| Maximum diversification | `03_Max_Diversification.ipynb` | Vision trades / multi-asset 1m |
| Robust covariance | `04_Robust_Covariance.ipynb` | Vision trades / multi-asset 1m |
| Crowding / WPC proxy | `05_Crowding_WPC.ipynb` | Vision trades / multi-asset 1m |
| Minimum CVaR | `06_Min_CVaR.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Performance_Measurement.ipynb`** | Sharpe / Sortino / Calmar on EW and momentum sleeves. |
| **`02_InvVol_RiskParity_GMV.ipynb`** | Traditional risk-based allocations on crypto. |
| **`03_Max_Diversification.ipynb`** | Diversification ratio across risk-based portfolios. |
| **`04_Robust_Covariance.ipynb`** | Sample vs LW-style vs EWMA risk models. |
| **`05_Crowding_WPC.ipynb`** | Sleeve correlation as crowding / WPC stand-in. |
| **`06_Min_CVaR.ipynb`** | Min-CVaR candidate search vs EW/GMV. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
