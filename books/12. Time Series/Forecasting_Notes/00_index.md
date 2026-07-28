# Forecasting Notes

**PDF:** `Forecasting.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Baselines | `01_Baseline_Forecasts.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA | `02_ARIMA.ipynb` | Vision trades / BTC+ETH 5m |
| Seasonality | `03_Seasonality.ipynb` | Vision trades / BTC+ETH 5m |
| Vol forecast | `04_GARCH_Vol_Forecast.ipynb` | Vision trades / BTC+ETH 5m |
| Eval metrics | `05_Eval_Metrics.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Baseline_Forecasts.ipynb`** | Zero/mean/AR1 forecast horse-race. |
| **`02_ARIMA.ipynb`** | ARIMA forecasts on BTC returns. |
| **`03_Seasonality.ipynb`** | Intraday seasonal profiles. |
| **`04_GARCH_Vol_Forecast.ipynb`** | GARCH as volatility forecast engine. |
| **`05_Eval_Metrics.ipynb`** | RMSE/MAE comparison. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
