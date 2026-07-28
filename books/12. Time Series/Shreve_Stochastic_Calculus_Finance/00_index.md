# Shreve — Stochastic Calculus and Finance

**PDF:** `Shreve. Stochastic Calculus and Finance.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Random walk | `01_Random_Walk.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `02_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian/QV | `03_Brownian_QV.ipynb` | Vision trades / BTC+ETH 5m |
| GBM MC | `04_GBM_MC.ipynb` | Vision trades / BTC+ETH 5m |
| Filtering | `05_Kalman.ipynb` | Vision trades / BTC+ETH 5m |
| Vol | `06_GARCH_Vol.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Random_Walk.ipynb`** | Discrete RW diagnostics. |
| **`02_Martingale.ipynb`** | MDH empirics. |
| **`03_Brownian_QV.ipynb`** | Quadratic variation. |
| **`04_GBM_MC.ipynb`** | GBM option smoke. |
| **`05_Kalman.ipynb`** | State estimation. |
| **`06_GARCH_Vol.ipynb`** | Empirical vol vs const σ. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
