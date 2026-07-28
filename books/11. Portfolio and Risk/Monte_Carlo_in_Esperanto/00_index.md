# Monte Carlo in Esperanto

**PDF:** `Monte Carlo in Esperanto.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Payoff DSL / vanilla | `01_Payoff_DSL_Vanilla.ipynb` | Vision trades / multi-asset 1m |
| Exotic path payoff | `02_Exotic_Path_Payoff.ipynb` | Vision trades / multi-asset 1m |
| Multi-dim basket | `03_MultiDim_Basket.ipynb` | Vision trades / multi-asset 1m |
| Risk-neutral vs real-world | `04_Risk_Neutral_vs_Real.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Payoff_DSL_Vanilla.ipynb`** | Express call/put payoffs separately from the MC engine. |
| **`02_Exotic_Path_Payoff.ipynb`** | Pathwise Asian-style average payoff via MC. |
| **`03_MultiDim_Basket.ipynb`** | Basket / portfolio loss distribution from joint returns. |
| **`04_Risk_Neutral_vs_Real.ipynb`** | Contrast pricing MC with real-world bootstrap VaR. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
