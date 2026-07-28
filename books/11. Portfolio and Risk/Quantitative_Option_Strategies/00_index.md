# Quantitative Option Strategies

**PDF:** `Quantitative Option Strategies.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Covered call / protective put | `01_Covered_Call_Protective_Put.ipynb` | Vision trades / multi-asset 1m |
| RV vs premium | `02_RV_vs_Premium.ipynb` | Vision trades / multi-asset 1m |
| VaR of overlays | `03_VaR_Of_Overlays.ipynb` | Vision trades / multi-asset 1m |
| Delta hedge proxy | `04_Delta_Hedge_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Covered_Call_Protective_Put.ipynb`** | Pathwise overlay P&L on BTC. |
| **`02_RV_vs_Premium.ipynb`** | BS/MC premium from RV vs path outcome. |
| **`03_VaR_Of_Overlays.ipynb`** | Tail risk of underlying vs overlay-style returns. |
| **`04_Delta_Hedge_Proxy.ipynb`** | Dynamic hedge bleed under funding-like costs. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
