# Forecasting Fundamentals

**PDF:** `Forecasting Fundamentals.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Naive vs mean | `01_Naive_vs_Mean.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA | `02_ARIMA.ipynb` | Vision trades / BTC+ETH 5m |
| Trend filters | `03_Filters_Trend.ipynb` | Vision trades / BTC+ETH 5m |
| Seasonality | `04_Seasonality.ipynb` | Vision trades / BTC+ETH 5m |
| Breaks | `05_Breaks.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Naive_vs_Mean.ipynb`** | Simple forecast benchmarks. |
| **`02_ARIMA.ipynb`** | ARIMA fit/forecast. |
| **`03_Filters_Trend.ipynb`** | EMA/HP trend extraction. |
| **`04_Seasonality.ipynb`** | Hour-of-day effects. |
| **`05_Breaks.ipynb`** | CUSUM / mean-shift diagnostics. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
