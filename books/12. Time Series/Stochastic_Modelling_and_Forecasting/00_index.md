# Stochastic Modelling and Forecasting

**PDF:** `Stochastic Modelling and Foreacasting.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Stationarity | `01_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA | `02_ARIMA.ipynb` | Vision trades / BTC+ETH 5m |
| GARCH | `03_GARCH.ipynb` | Vision trades / BTC+ETH 5m |
| Kalman | `04_Kalman.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast eval | `05_Forecast_Eval.ipynb` | Vision trades / BTC+ETH 5m |
| Monte Carlo | `06_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Stationarity.ipynb`** | Stationarity for stochastic models. |
| **`02_ARIMA.ipynb`** | ARIMA forecasting. |
| **`03_GARCH.ipynb`** | Conditional vol modelling. |
| **`04_Kalman.ipynb`** | State-space / Kalman trend. |
| **`05_Forecast_Eval.ipynb`** | Out-of-sample metrics. |
| **`06_Monte_Carlo.ipynb`** | GBM scenario paths. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
