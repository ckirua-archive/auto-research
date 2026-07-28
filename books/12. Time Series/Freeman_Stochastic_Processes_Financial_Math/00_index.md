# Freeman — Stochastic Processes and Financial Mathematics

**PDF:** `Freeman. Stochastic Processes and Financial Mathematics.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Stationarity | `01_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |
| RW/Martingale | `02_RW_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `03_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| Kalman | `04_Kalman.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `05_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| OU | `06_Stochastic_Models.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Stationarity.ipynb`** | Stationarity tests. |
| **`02_RW_Martingale.ipynb`** | VR & MDH. |
| **`03_Brownian.ipynb`** | QV. |
| **`04_Kalman.ipynb`** | Filtering. |
| **`05_Monte_Carlo.ipynb`** | Pricing smoke. |
| **`06_Stochastic_Models.ipynb`** | OU fit. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
