# Time-Series Analysis Guide (ARIMA chapter)

**PDF:** `Time Series Analysis Guide.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Stationarity | `01_Stationarity_Diagnostics.ipynb` | Vision trades / BTC+ETH 5m |
| ACF/PACF | `02_ACF_PACF.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA(p,d,q) | `03_ARIMA_Fit.ipynb` | Vision trades / BTC+ETH 5m |
| Seasonality | `04_Seasonality_Trend.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast eval | `05_Forecast_Evaluation.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Stationarity_Diagnostics.ipynb`** | Stationarity tests before ARIMA. |
| **`02_ACF_PACF.ipynb`** | Lag patterns for p,q identification. |
| **`03_ARIMA_Fit.ipynb`** | Fit ARIMA and evaluate forecasts. |
| **`04_Seasonality_Trend.ipynb`** | Trend/seasonal decomposition on hourly BTC. |
| **`05_Forecast_Evaluation.ipynb`** | Compare naive/mean/AR forecasts. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
