# Tsay — Analysis of Financial Time Series

**PDF:** `Tsay. Analysis of Financial Time Series.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Stationarity & returns | `01_Stationarity_Returns.ipynb` | Vision trades / BTC+ETH 5m |
| ACF/PACF & ARMA | `02_ACF_PACF_ARMA.ipynb` | Vision trades / BTC+ETH 5m |
| ARIMA forecast | `03_ARIMA_Forecast.ipynb` | Vision trades / BTC+ETH 5m |
| GARCH volatility | `04_GARCH_Volatility.ipynb` | Vision trades / BTC+ETH 5m |
| Cointegration | `05_Cointegration_Pairs.ipynb` | Vision trades / BTC+ETH 5m |
| Microstructure | `06_Microstructure_Trades.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Stationarity_Returns.ipynb`** | ADF/KPSS on BTC/ETH levels vs returns. |
| **`02_ACF_PACF_ARMA.ipynb`** | ACF/PACF identification on crypto returns. |
| **`03_ARIMA_Forecast.ipynb`** | ARIMA(1,0,1) fit and holdout 1-step RMSE. |
| **`04_GARCH_Volatility.ipynb`** | GARCH(1,1) MLE on BTC returns. |
| **`05_Cointegration_Pairs.ipynb`** | Engle–Granger BTC–ETH spread. |
| **`06_Microstructure_Trades.ipynb`** | Trade ACF, Roll spread, durations. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
