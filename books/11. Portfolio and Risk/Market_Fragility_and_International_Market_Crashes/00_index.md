# Market Fragility and International Market Crashes

**PDF:** `Market fragility and international market crashes.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Systemic factor loading | `01_Systemic_Factor_Loading.ipynb` | Vision trades / multi-asset 1m |
| Joint crash probability | `02_Joint_Crash_Probability.ipynb` | Vision trades / multi-asset 1m |
| Stress correlation | `03_Stress_Correlation.ipynb` | Vision trades / multi-asset 1m |
| Drawdown vs fragility | `04_Drawdown_Fragility.ipynb` | Vision trades / multi-asset 1m |
| PCA integration | `05_PCA_Integration.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Systemic_Factor_Loading.ipynb`** | Rolling avg |PC1| as fragility measure. |
| **`02_Joint_Crash_Probability.ipynb`** | Conditional joint-crash prob by fragility tercile. |
| **`03_Stress_Correlation.ipynb`** | Calm vs stress correlation matrices. |
| **`04_Drawdown_Fragility.ipynb`** | Drawdowns aligned with stress regimes. |
| **`05_PCA_Integration.ipynb`** | PC1 as world-market factor proxy on crypto basket. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
