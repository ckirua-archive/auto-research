# Derivatives Debacles (Kuprianov)

**PDF:** `kuprov.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Stacked hedge (MG proxy) | `01_Stacked_Hedge_MG_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Margin spiral | `02_Margin_Spiral.ipynb` | Vision trades / multi-asset 1m |
| VaR limits breach | `03_VaR_Limits_Breach.ipynb` | Vision trades / multi-asset 1m |
| Stress correlation | `04_Stress_Correlation.ipynb` | Vision trades / multi-asset 1m |
| Vol / funding drag | `05_Vol_and_Funding_Drag.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Stacked_Hedge_MG_Proxy.ipynb`** | Short-term stacked hedge of long exposure — roll bleed. |
| **`02_Margin_Spiral.ipynb`** | Forced de-leveraging when DD breaches a threshold. |
| **`03_VaR_Limits_Breach.ipynb`** | Historical VaR vs realized P&L tails. |
| **`04_Stress_Correlation.ipynb`** | Diversification failure under stress. |
| **`05_Vol_and_Funding_Drag.ipynb`** | Vol regimes and funding-like drag on hedges. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
