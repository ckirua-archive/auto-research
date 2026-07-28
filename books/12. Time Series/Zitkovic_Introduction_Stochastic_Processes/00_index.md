# Žitković — Introduction to Stochastic Processes

**PDF:** `Zitkovic. Introduction to Stochastic Processes - Lecture Notes.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Markov chains | `01_Markov_Chain.ipynb` | Vision trades / BTC+ETH 5m |
| Random walk | `02_Random_Walk.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `03_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `04_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| Stationarity | `05_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Markov_Chain.ipynb`** | Empirical transition P. |
| **`02_Random_Walk.ipynb`** | VR. |
| **`03_Martingale.ipynb`** | MDH. |
| **`04_Brownian.ipynb`** | QV. |
| **`05_Stationarity.ipynb`** | Stationarity. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
