# Block — Stochastic Processes and Mathematics of Finance

**PDF:** `Block. Stochastic Processes and the Mathematics of Finance.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Random walk | `01_RW.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `02_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `03_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `04_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| Vol | `05_GARCH.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_RW.ipynb`** | RW tests. |
| **`02_Martingale.ipynb`** | MDH. |
| **`03_Brownian.ipynb`** | QV. |
| **`04_Monte_Carlo.ipynb`** | GBM paths. |
| **`05_GARCH.ipynb`** | Empirical vol dynamics. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
