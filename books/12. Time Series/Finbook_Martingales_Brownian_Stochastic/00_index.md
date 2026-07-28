# Financial Math Notes — Martingales & Brownian Motion

**PDF:** `finbook.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Martingales | `01_Martingales.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian motion | `02_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| RW limit | `03_Random_Walk_Limit.ipynb` | Vision trades / BTC+ETH 5m |
| Monte Carlo | `04_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| Filtering | `05_Kalman.ipynb` | Vision trades / BTC+ETH 5m |
| OU/AR | `06_Stochastic_Models.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Martingales.ipynb`** | Discrete martingale empirics. |
| **`02_Brownian.ipynb`** | QV and Gaussian increments. |
| **`03_Random_Walk_Limit.ipynb`** | VR / scaling. |
| **`04_Monte_Carlo.ipynb`** | GBM simulation. |
| **`05_Kalman.ipynb`** | Local-level filter. |
| **`06_Stochastic_Models.ipynb`** | OU fit on log prices. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
