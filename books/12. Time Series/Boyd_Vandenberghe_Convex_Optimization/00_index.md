# Boyd & Vandenberghe — Convex Optimization

**PDF:** `bv_cvxbook.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| QP portfolio | `01_QP_Portfolio.ipynb` | Vision trades / BTC+ETH 5m |
| Least squares/Kalman | `02_Kalman_LeastSquares.ipynb` | Vision trades / BTC+ETH 5m |
| Filters | `03_Filters.ipynb` | Vision trades / BTC+ETH 5m |
| Eval | `04_Forecast_Eval.ipynb` | Vision trades / BTC+ETH 5m |
| Vol | `05_GARCH_Vol_Target.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_QP_Portfolio.ipynb`** | Mean-variance QP. |
| **`02_Kalman_LeastSquares.ipynb`** | Recursive LS. |
| **`03_Filters.ipynb`** | Trend as regularized LS (HP). |
| **`04_Forecast_Eval.ipynb`** | Loss metrics. |
| **`05_GARCH_Vol_Target.ipynb`** | Vol constraint proxy. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
