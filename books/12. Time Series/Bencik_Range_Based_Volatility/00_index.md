# Benčík — Range-based Volatility Estimation

**PDF:** `wp_2014_34_bencik.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Parkinson/GK | `01_Parkinson_GK.ipynb` | Vision trades / BTC+ETH 5m |
| GARCH compare | `02_GARCH_Compare.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast eval | `03_Forecast_Eval.ipynb` | Vision trades / BTC+ETH 5m |
| Spectral | `04_Spectral.ipynb` | Vision trades / BTC+ETH 5m |
| Microstructure | `05_Microstructure.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Parkinson_GK.ipynb`** | Range estimators vs close-to-close. |
| **`02_GARCH_Compare.ipynb`** | GARCH vol vs range vol. |
| **`03_Forecast_Eval.ipynb`** | Vol/return forecast metrics. |
| **`04_Spectral.ipynb`** | PSD of returns. |
| **`05_Microstructure.ipynb`** | Trade noise vs range. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
