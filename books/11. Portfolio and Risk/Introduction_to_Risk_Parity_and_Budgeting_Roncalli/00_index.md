# Introduction to Risk Parity and Budgeting (Roncalli)

**PDF:** `Introduction to Risk Parity and Budgeting (Roncalli, Thierry) (z-lib.org).pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Modern portfolio theory | `01_Modern_Portfolio_Theory.ipynb` | Vision trades / multi-asset 1m |
| ERC definition | `02_ERC_Definition.ipynb` | Vision trades / multi-asset 1m |
| Risk budgeting extensions | `03_Risk_Budgeting_Extensions.ipynb` | Vision trades / multi-asset 1m |
| Risk-based indexation | `04_Risk_Based_Indexation.ipynb` | Vision trades / multi-asset 1m |
| Multi-asset risk parity | `05_Multi_Asset_Parity.ipynb` | Vision trades / multi-asset 1m |
| Covariance practice | `06_Covariance_Practice.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Modern_Portfolio_Theory.ipynb`** | Efficient frontier and tangency-style portfolios. |
| **`02_ERC_Definition.ipynb`** | ERC numerical solution and %RC. |
| **`03_Risk_Budgeting_Extensions.ipynb`** | InvVol vs ERC vs EW risk budgets. |
| **`04_Risk_Based_Indexation.ipynb`** | Risk-based index construction comparison. |
| **`05_Multi_Asset_Parity.ipynb`** | Vol-targeted multi-asset risk parity sleeve. |
| **`06_Covariance_Practice.ipynb`** | Σ estimation choices feeding ERC/MV. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
