# Advanced Course in Asset Management (Roncalli)

**PDF:** `AM-Lectures.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Markowitz / CAPM / Black–Litterman | `01_Markowitz_CAPM_BlackLitterman.ipynb` | Vision trades / multi-asset 1m |
| Covariance regularization | `02_Covariance_Regularization.ipynb` | Vision trades / multi-asset 1m |
| ERC / risk budgeting | `03_ERC_Risk_Budgeting.ipynb` | Vision trades / multi-asset 1m |
| Risk-based indexation | `04_Risk_Based_Indexation.ipynb` | Vision trades / multi-asset 1m |
| Factor / ARP proxy | `05_Factor_ARP_Proxy.ipynb` | Vision trades / multi-asset 1m |
| CVaR / climate-risk proxy | `06_CVaR_ESG_Risk_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Markowitz_CAPM_BlackLitterman.ipynb`** | Equilibrium π and BL posterior weights on a crypto panel. |
| **`02_Covariance_Regularization.ipynb`** | Sample vs shrinkage vs EWMA Σ for portfolio practice. |
| **`03_ERC_Risk_Budgeting.ipynb`** | Equal risk contribution weights and %RC diagnostics. |
| **`04_Risk_Based_Indexation.ipynb`** | EW / InvVol / GMV / MDP comparison. |
| **`05_Factor_ARP_Proxy.ipynb`** | PCA factors as a stand-in for smart-beta / ARP building blocks. |
| **`06_CVaR_ESG_Risk_Proxy.ipynb`** | Min-CVaR weights as a stand-in for tail/climate risk budgeting. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
