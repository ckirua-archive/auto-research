# Quantitative Portfolio Management (Isichenko)

**PDF:** `Michael Isichenko - Quantitative Portfolio Management_ The Art and Science of Statistical Arbitrage-Wiley (2021).pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Tick / bar data | `01_Tick_Bar_Data.ipynb` | Vision trades / multi-asset 1m |
| Linear vs log returns | `02_Linear_vs_Log_Returns.ipynb` | Vision trades / multi-asset 1m |
| Technical forecasts | `03_Technical_Forecasts.ipynb` | Vision trades / multi-asset 1m |
| Stat-arb residual | `04_StatArb_Residual.ipynb` | Vision trades / multi-asset 1m |
| PCA risk model | `05_PCA_Risk_Model.ipynb` | Vision trades / multi-asset 1m |
| Backtest discipline | `06_Backtest_Discipline.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Tick_Bar_Data.ipynb`** | Vision trades → bars; Roll spread. |
| **`02_Linear_vs_Log_Returns.ipynb`** | Compare simple vs log return metrics on sleeves. |
| **`03_Technical_Forecasts.ipynb`** | Momentum forecast sleeve vs buy&hold. |
| **`04_StatArb_Residual.ipynb`** | Residual z-score trading BTC–ETH. |
| **`05_PCA_Risk_Model.ipynb`** | PCA factors for residualization. |
| **`06_Backtest_Discipline.ipynb`** | IS/OOS and lookahead pitfalls. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
