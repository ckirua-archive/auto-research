# Karlin & Taylor — First Course in Stochastic Processes

**PDF:** `karlin_s_taylor_h_m_a_first_course_in_stochastic_processes.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Markov | `01_Markov.ipynb` | Vision trades / BTC+ETH 5m |
| Random walk | `02_RW.ipynb` | Vision trades / BTC+ETH 5m |
| Stationarity | `03_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |
| Spectral | `04_Spectral.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `05_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `06_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Markov.ipynb`** | Transition matrix. |
| **`02_RW.ipynb`** | VR. |
| **`03_Stationarity.ipynb`** | Stationarity tests. |
| **`04_Spectral.ipynb`** | PSD. |
| **`05_Brownian.ipynb`** | QV. |
| **`06_Monte_Carlo.ipynb`** | Path simulation. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
