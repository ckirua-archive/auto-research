# Thesis: Bubbles and Crashes (Schatz)

**PDF:** `Thesis_Schatz_final.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Bubble / momentum horizon | `01_Bubble_Momentum_Horizon.ipynb` | Vision trades / multi-asset 1m |
| Crash drawdowns | `02_Crash_Drawdown.ipynb` | Vision trades / multi-asset 1m |
| Jump day detection | `03_Jump_Day_Detection.ipynb` | Vision trades / multi-asset 1m |
| Hedge during bubble | `04_Hedge_During_Bubble.ipynb` | Vision trades / multi-asset 1m |
| Fragility loading | `05_Fragility_Loading.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Bubble_Momentum_Horizon.ipynb`** | Time-varying momentum horizons as bubble proxy. |
| **`02_Crash_Drawdown.ipynb`** | Drawdown path and stress corr around crashes. |
| **`03_Jump_Day_Detection.ipynb`** | Quantile jump bars and vol spikes. |
| **`04_Hedge_During_Bubble.ipynb`** | Quadratic/stacked hedge P&L in trending markets. |
| **`05_Fragility_Loading.ipynb`** | Systemic loading around crash coincidence. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
