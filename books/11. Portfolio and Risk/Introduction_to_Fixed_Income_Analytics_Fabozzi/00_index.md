# Introduction to Fixed Income Analytics (Fabozzi & Mann)

**PDF:** `Introduction to Fixed Income Analytics Relative Value Analysis, Risk Measures, and Valuation.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| TVM / discounting | `01_TVM_Discounting.ipynb` | Vision trades / multi-asset 1m |
| Spot / forward curve | `02_Spot_Forward_Curve.ipynb` | Vision trades / multi-asset 1m |
| Duration risk measures | `03_Duration_Risk_Measures.ipynb` | Vision trades / multi-asset 1m |
| Relative value residual | `04_Relative_Value_Residual.ipynb` | Vision trades / multi-asset 1m |
| Embedded option proxy | `05_Embedded_Option_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_TVM_Discounting.ipynb`** | Synthetic discount curve and PV tools. |
| **`02_Spot_Forward_Curve.ipynb`** | PCA level/slope as spot/forward dynamics proxy. |
| **`03_Duration_Risk_Measures.ipynb`** | DV01 / key-rate style shock P&L. |
| **`04_Relative_Value_Residual.ipynb`** | Residual z-scores as RV analytics. |
| **`05_Embedded_Option_Proxy.ipynb`** | Option overlay path P&L as OAS intuition. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
