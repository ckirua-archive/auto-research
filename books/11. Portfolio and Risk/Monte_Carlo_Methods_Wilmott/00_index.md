# Monte Carlo Methods (Wilmott article)

**PDF:** `Monte Carlo Methods.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| MC architecture / GBM | `01_MC_Architecture_GBM.ipynb` | Vision trades / multi-asset 1m |
| MC VaR | `02_MC_VaR.ipynb` | Vision trades / multi-asset 1m |
| Variance reduction proxy | `03_VarRed_Control_Variate.ipynb` | Vision trades / multi-asset 1m |
| Multi-asset MC risk | `04_MultiAsset_MC_Risk.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_MC_Architecture_GBM.ipynb`** | Path generator + payoff separation for vanilla options. |
| **`02_MC_VaR.ipynb`** | Parametric vs bootstrap Monte Carlo VaR. |
| **`03_VarRed_Control_Variate.ipynb`** | MC call vs BS as control-variate baseline. |
| **`04_MultiAsset_MC_Risk.ipynb`** | Portfolio CVaR from empirical joint returns (MC-like). |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
