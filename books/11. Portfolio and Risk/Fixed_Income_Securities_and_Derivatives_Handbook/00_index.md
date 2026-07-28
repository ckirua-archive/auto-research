# Fixed Income Securities and Derivatives Handbook

**PDF:** `Fixed Income Securities and Derivatives Handbook. Analysis  Valuation.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Discount factors / pricing | `01_Discount_Factors_Pricing.ipynb` | Vision trades / multi-asset 1m |
| Duration / convexity | `02_Duration_Convexity.ipynb` | Vision trades / multi-asset 1m |
| Spot / forward proxy | `03_Spot_Forward_Proxy.ipynb` | Vision trades / multi-asset 1m |
| FI RV residual proxy | `04_FI_RV_Residual.ipynb` | Vision trades / multi-asset 1m |
| Rate-vol proxy targeting | `05_Rate_Vol_Target.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Discount_Factors_Pricing.ipynb`** | Synthetic DF curve and zero pricing. |
| **`02_Duration_Convexity.ipynb`** | Modified duration and DV01 scenario P&L. |
| **`03_Spot_Forward_Proxy.ipynb`** | PCA factors as level/slope/curve forwards proxy. |
| **`04_FI_RV_Residual.ipynb`** | Mean-reverting residual as curve RV stand-in. |
| **`05_Rate_Vol_Target.ipynb`** | Vol targeting a rates-like sleeve. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
