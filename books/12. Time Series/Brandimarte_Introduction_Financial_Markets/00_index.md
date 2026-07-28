# Brandimarte — Introduction to Financial Markets

**PDF:** `Brandimarte. An Introduction to Financial Markets. A Quantitative Approach.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Returns | `01_Returns_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA | `02_ARIMA.ipynb` | Vision trades / BTC+ETH 5m |
| GARCH | `03_GARCH.ipynb` | Vision trades / BTC+ETH 5m |
| Coint | `04_Cointegration.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `05_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| VAR | `06_VAR.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Returns_Stationarity.ipynb`** | Stationarity of returns. |
| **`02_ARIMA.ipynb`** | ARIMA. |
| **`03_GARCH.ipynb`** | Vol. |
| **`04_Cointegration.ipynb`** | BTC-ETH. |
| **`05_Monte_Carlo.ipynb`** | Simulation. |
| **`06_VAR.ipynb`** | BTC/ETH VAR. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
