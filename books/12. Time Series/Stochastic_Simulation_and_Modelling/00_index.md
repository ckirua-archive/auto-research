# Stochastic Simulation and Modelling

**PDF:** `Stochastic simulation and modelling.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Monte Carlo | `01_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| Markov | `02_Markov.ipynb` | Vision trades / BTC+ETH 5m |
| GARCH | `03_GARCH.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `04_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast | `05_Forecast.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Monte_Carlo.ipynb`** | GBM MC. |
| **`02_Markov.ipynb`** | Chain simulation. |
| **`03_GARCH.ipynb`** | Vol simulation engine. |
| **`04_Brownian.ipynb`** | QV checks. |
| **`05_Forecast.ipynb`** | Simulated forecast distributions. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
