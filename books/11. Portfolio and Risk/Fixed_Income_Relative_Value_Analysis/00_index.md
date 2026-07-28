# Fixed Income Relative Value Analysis

**PDF:** `Fixed income relative value analysis  a practitioners guide to the theory, tools, and trades.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Mean reversion RV | `01_Mean_Reversion_RV.ipynb` | Vision trades / multi-asset 1m |
| PCA curve factors | `02_PCA_Curve_Factors.ipynb` | Vision trades / multi-asset 1m |
| Rich/cheap residual | `03_Rich_Cheap_Residual.ipynb` | Vision trades / multi-asset 1m |
| PCA hedge ratios | `04_Hedge_Ratios_PCA.ipynb` | Vision trades / multi-asset 1m |
| Stress correlation break | `05_Stress_Corr_Break.ipynb` | Vision trades / multi-asset 1m |
| RV backtest pitfalls | `06_Backtest_RV_Pitfalls.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Mean_Reversion_RV.ipynb`** | OU half-life and z-scores on BTC–ETH residual. |
| **`02_PCA_Curve_Factors.ipynb`** | PCA eigenvectors as level/slope/butterfly proxies. |
| **`03_Rich_Cheap_Residual.ipynb`** | Residual z-score as rich/cheap signal. |
| **`04_Hedge_Ratios_PCA.ipynb`** | Factor-neutral residual after PC1/PC2 hedge. |
| **`05_Stress_Corr_Break.ipynb`** | Calm vs stress corr — PCA pitfall of unstable factors. |
| **`06_Backtest_RV_Pitfalls.ipynb`** | IS/OOS decay for threshold rules on residuals. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
