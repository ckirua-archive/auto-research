# CVX Portfolio (Boyd) — TS folder copy

**PDF:** `cvx_portfolio.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| QP | `01_QP.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast inputs | `02_Forecast_Inputs.ipynb` | Vision trades / BTC+ETH 5m |
| Risk vol | `03_GARCH_Risk.ipynb` | Vision trades / BTC+ETH 5m |
| Signals | `04_Kalman_Signals.ipynb` | Vision trades / BTC+ETH 5m |
| Coint | `05_Cointegration.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_QP.ipynb`** | Single-period QP. |
| **`02_Forecast_Inputs.ipynb`** | Return forecast quality. |
| **`03_GARCH_Risk.ipynb`** | Vol for risk terms. |
| **`04_Kalman_Signals.ipynb`** | Filtered signals. |
| **`05_Cointegration.ipynb`** | Relative-value residual. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
