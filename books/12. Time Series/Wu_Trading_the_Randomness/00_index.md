# Wu — Trading the Randomness

**PDF:** `Wu. Trading the Randomness.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| RW with drift | `01_Random_Walk_Drift.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `02_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| Trend filter | `03_Trend_Filter.ipynb` | Vision trades / BTC+ETH 5m |
| Edge | `04_Forecast_Edge.ipynb` | Vision trades / BTC+ETH 5m |
| Monte Carlo | `05_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Random_Walk_Drift.ipynb`** | VR and drift diagnostics. |
| **`02_Martingale.ipynb`** | Fair-game tests. |
| **`03_Trend_Filter.ipynb`** | EMA/HP as trend force proxy. |
| **`04_Forecast_Edge.ipynb`** | Forecast vs zero under drift. |
| **`05_Monte_Carlo.ipynb`** | Simulate RW with drift paths. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
