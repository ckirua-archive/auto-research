# Convex Optimization Slides (Boyd & Vandenberghe)

**PDF:** `bv_cvxslides.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Portfolio as convex problem | `01_Portfolio_as_Convex_Problem.ipynb` | Vision trades / multi-asset 1m |
| Least squares / beta | `02_Least_Squares_Beta.ipynb` | Vision trades / multi-asset 1m |
| Constraints / regularization | `03_Constraints_Regularization.ipynb` | Vision trades / multi-asset 1m |
| Risk-return tradeoff | `04_Risk_Return_Tradeoff.ipynb` | Vision trades / multi-asset 1m |
| CVaR convex risk | `05_CVaR_Convex_Risk.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Portfolio_as_Convex_Problem.ipynb`** | Long-only QP risk/return with box constraints. |
| **`02_Least_Squares_Beta.ipynb`** | LS factor loadings as least-squares. |
| **`03_Constraints_Regularization.ipynb`** | Box constraints vs unconstrained long-only. |
| **`04_Risk_Return_Tradeoff.ipynb`** | Frontier from convex risk-return objectives. |
| **`05_CVaR_Convex_Risk.ipynb`** | CVaR as a convex risk measure in allocation. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
