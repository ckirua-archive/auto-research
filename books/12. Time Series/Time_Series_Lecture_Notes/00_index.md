# Time Series Lecture Notes

**PDF:** `Time Series.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Trend & seasonality | `01_Trend_Seasonality.ipynb` | Vision trades / BTC+ETH 5m |
| Stationarity | `02_Stationary_Processes.ipynb` | Vision trades / BTC+ETH 5m |
| AR & MA | `03_AR_MA.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA | `04_ARIMA.ipynb` | Vision trades / BTC+ETH 5m |
| Spectral | `05_Spectral.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast eval | `06_Forecast_Eval.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Trend_Seasonality.ipynb`** | Decompose trend/seasonality/residuals. |
| **`02_Stationary_Processes.ipynb`** | Stationarity tests on crypto panel. |
| **`03_AR_MA.ipynb`** | ACF/PACF for AR vs MA. |
| **`04_ARIMA.ipynb`** | ARIMA smoke forecast. |
| **`05_Spectral.ipynb`** | Periodogram / Welch PSD. |
| **`06_Forecast_Eval.ipynb`** | Holdout RMSE horse-race. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
