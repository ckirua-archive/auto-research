# Longevity Risk Management Models and Hedging Strategies

**PDF:** `Longevity Risk Management Models and Hedging Strategies.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Rare-event / longevity greek proxy | `01_Rare_Event_Tail_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Delta hedge rare risk | `02_Delta_Hedge_Rare_Risk.ipynb` | Vision trades / multi-asset 1m |
| Asymmetry in volatility | `03_Asymmetry_Vol_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Stress scenario | `04_Stress_Scenario.ipynb` | Vision trades / multi-asset 1m |
| MC liability proxy | `05_MC_Liability_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Rare_Event_Tail_Proxy.ipynb`** | IV wings / tail-on-vol sensitivity as longevity-greek stand-in. |
| **`02_Delta_Hedge_Rare_Risk.ipynb`** | Stacked hedge of a long-horizon liability with short instruments. |
| **`03_Asymmetry_Vol_Proxy.ipynb`** | Left vs right tail VaR/ES asymmetry. |
| **`04_Stress_Scenario.ipynb`** | Stress correlation and drawdown under crash bars. |
| **`05_MC_Liability_Proxy.ipynb`** | Monte Carlo horizon loss distribution. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
