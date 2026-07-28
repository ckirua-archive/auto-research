# Business Forecasting Methods

**PDF:** `Business Forecasting Methods.PDF`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Baselines | `01_Forecast_Baselines.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA | `02_ARIMA.ipynb` | Vision trades / BTC+ETH 5m |
| Seasonality | `03_Seasonality.ipynb` | Vision trades / BTC+ETH 5m |
| Evaluation | `04_Eval.ipynb` | Vision trades / BTC+ETH 5m |
| Volatility | `05_GARCH_Vol.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Forecast_Baselines.ipynb`** | Business-style baseline forecasts on BTC. |
| **`02_ARIMA.ipynb`** | ARIMA application. |
| **`03_Seasonality.ipynb`** | Seasonal decomposition. |
| **`04_Eval.ipynb`** | Accuracy metrics. |
| **`05_GARCH_Vol.ipynb`** | Vol forecasts for risk in plans. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
