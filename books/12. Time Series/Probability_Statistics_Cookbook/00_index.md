# Probability and Statistics Cookbook

**PDF:** `Probability and Statistics Cookbook.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Distributions | `01_Distributions.ipynb` | Vision trades / BTC+ETH 5m |
| ACF | `02_ACF.ipynb` | Vision trades / BTC+ETH 5m |
| Stationarity | `03_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |
| Tests/breaks | `04_Hypothesis_Breaks.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast | `05_Forecast.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Distributions.ipynb`** | Return diagnostics. |
| **`02_ACF.ipynb`** | Dependence. |
| **`03_Stationarity.ipynb`** | ADF/KPSS. |
| **`04_Hypothesis_Breaks.ipynb`** | CUSUM/t tests. |
| **`05_Forecast.ipynb`** | Error metrics. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
