# BARRA Handbook (US)

**PDF:** `barra_handbook_US.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Why risk matters | `01_Why_Risk_Matters.ipynb` | Vision trades / multi-asset 1m |
| Diversification | `02_Diversification.ipynb` | Vision trades / multi-asset 1m |
| MFM factor model | `03_MFM_Factor_Model.ipynb` | Vision trades / multi-asset 1m |
| PCA statistical factors | `04_PCA_Statistical_Factors.ipynb` | Vision trades / multi-asset 1m |
| Portfolio risk decomposition | `05_Portfolio_Risk_Decomp.ipynb` | Vision trades / multi-asset 1m |
| Covariance forecasting | `06_Cov_Forecasting.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Why_Risk_Matters.ipynb`** | Risk-adjusted performance vs raw return. |
| **`02_Diversification.ipynb`** | Diversification ratio and risk-based weights. |
| **`03_MFM_Factor_Model.ipynb`** | Factor + specific risk decomposition. |
| **`04_PCA_Statistical_Factors.ipynb`** | Statistical factors via SVD. |
| **`05_Portfolio_Risk_Decomp.ipynb`** | Systematic vs specific variance for EW book. |
| **`06_Cov_Forecasting.ipynb`** | EWMA / shrinkage for risk forecasting. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
