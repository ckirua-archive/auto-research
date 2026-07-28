# Beep Beep Trade Bonds Boop

**PDF:** `Beep-Beep-Trade-Bonds-Boop.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Discounting / bond math proxy | `01_Discounting_Bond_Math_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Duration risk | `02_Duration_Risk.ipynb` | Vision trades / multi-asset 1m |
| Curve steepener / butterfly proxy | `03_Curve_Steepener_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Carry / rolldown proxy | `04_Carry_Rolldown_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Futures stack / roll risk | `05_Futures_Stack_Risk.ipynb` | Vision trades / multi-asset 1m |
| Options on futures proxy | `06_Options_on_Futures_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Discounting_Bond_Math_Proxy.ipynb`** | Synthetic zeros, DV01, and parallel vs twist shocks. |
| **`02_Duration_Risk.ipynb`** | Modified duration / DV01 mapping of yield shocks to P&L. |
| **`03_Curve_Steepener_Proxy.ipynb`** | PCA level/slope/butterfly factors on a multi-asset 'curve' proxy. |
| **`04_Carry_Rolldown_Proxy.ipynb`** | Vol-targeted carry sleeve as a crypto stand-in for curve carry. |
| **`05_Futures_Stack_Risk.ipynb`** | Stacked hedge bleed and margin-style drawdowns. |
| **`06_Options_on_Futures_Proxy.ipynb`** | Covered call / protective put pathwise P&L with RV premium. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
