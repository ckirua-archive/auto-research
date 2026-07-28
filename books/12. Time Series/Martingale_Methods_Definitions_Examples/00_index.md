# Martingale Methods — Definitions and Examples

**PDF:** `Martingale Methods. Definitions and Examples.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Definitions empirics | `01_Martingale_Diff.ipynb` | Vision trades / BTC+ETH 5m |
| RW | `02_Random_Walk.ipynb` | Vision trades / BTC+ETH 5m |
| Stopping proxy | `03_Optional_Sampling_Proxy.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `04_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast null | `05_Forecast.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Martingale_Diff.ipynb`** | Empirical MDH checks. |
| **`02_Random_Walk.ipynb`** | VR tests. |
| **`03_Optional_Sampling_Proxy.ipynb`** | Wealth/drawdown under stopping. |
| **`04_Brownian.ipynb`** | QV and Gaussian increments. |
| **`05_Forecast.ipynb`** | Forecast skill under MDH. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
