# Martingale Theory

**PDF:** `Martingale Theory.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| MDH | `01_MDH.ipynb` | Vision trades / BTC+ETH 5m |
| Wealth paths | `02_Convergence_Wealth.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `03_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| Filtration | `04_Kalman_Filtration.ipynb` | Vision trades / BTC+ETH 5m |
| RW | `05_Random_Walk.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_MDH.ipynb`** | Martingale difference tests. |
| **`02_Convergence_Wealth.ipynb`** | Cumulative wealth / drawdown. |
| **`03_Brownian.ipynb`** | Quadratic variation. |
| **`04_Kalman_Filtration.ipynb`** | Kalman as filtration update. |
| **`05_Random_Walk.ipynb`** | VR diagnostics. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
