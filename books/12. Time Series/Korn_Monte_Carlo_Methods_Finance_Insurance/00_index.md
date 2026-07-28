# Korn et al. — Monte Carlo Methods in Finance

**PDF:** `Korn, Korn, Kroisandt. Monte Carlo Methods and Models in Finance and Insurance.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| GBM MC | `01_GBM_MC.ipynb` | Vision trades / BTC+ETH 5m |
| Brownian | `02_Brownian.ipynb` | Vision trades / BTC+ETH 5m |
| GARCH paths | `03_GARCH.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast/risk | `04_Var_Risk.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `05_Martingale_Pricing.ipynb` | Vision trades / BTC+ETH 5m |
| Range vol | `06_Range_Vol.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_GBM_MC.ipynb`** | Calibrated GBM paths. |
| **`02_Brownian.ipynb`** | QV. |
| **`03_GARCH.ipynb`** | Empirical vol for MC inputs. |
| **`04_Var_Risk.ipynb`** | MC vs historical metrics. |
| **`05_Martingale_Pricing.ipynb`** | Fair-game checks. |
| **`06_Range_Vol.ipynb`** | Vol inputs from OHLC. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
