# The Handbook of Portfolio Mathematics (Ralph Vince)

**PDF:** `The Handbook of Portfolio Mathematics Formulas for Optimal Allocation & Leverage , 0471757683, 9780471757689, 2007, by  Ralph Vince.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Kelly leverage | `01_Kelly_Leverage.ipynb` | Vision trades / multi-asset 1m |
| Fractional Kelly / drawdown | `02_Fractional_Kelly_DD.ipynb` | Vision trades / multi-asset 1m |
| Multi-asset allocation | `03_Multi_Asset_Allocation.ipynb` | Vision trades / multi-asset 1m |
| Risk of ruin proxy | `04_Risk_of_Ruin_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Vol-scaled leverage | `05_Vol_Scaled_Leverage.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Kelly_Leverage.ipynb`** | Kelly f*, growth curves, fractional Kelly. |
| **`02_Fractional_Kelly_DD.ipynb`** | Wealth paths at 0.25–1.5× Kelly. |
| **`03_Multi_Asset_Allocation.ipynb`** | MV allocation vs leverage choice. |
| **`04_Risk_of_Ruin_Proxy.ipynb`** | Tail loss / ES as ruin-related risk. |
| **`05_Vol_Scaled_Leverage.ipynb`** | Vol targeting as dynamic leverage rule. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
