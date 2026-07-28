# Wilmott — Introduces Quantitative Finance

**PDF:** `Paul Wilmott Introduces Quantitative Finance ( PDFDrive.com ).pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Returns/RW | `01_RW_Returns.ipynb` | Vision trades / BTC+ETH 5m |
| Volatility | `02_GARCH_Vol.ipynb` | Vision trades / BTC+ETH 5m |
| BM/BS MC | `03_Brownian_BS.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `04_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| Kalman | `05_Kalman.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast | `06_Forecast.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_RW_Returns.ipynb`** | RW diagnostics. |
| **`02_GARCH_Vol.ipynb`** | GARCH. |
| **`03_Brownian_BS.ipynb`** | GBM option smoke. |
| **`04_Martingale.ipynb`** | MDH. |
| **`05_Kalman.ipynb`** | Filtering hedge. |
| **`06_Forecast.ipynb`** | Forecast baselines. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
