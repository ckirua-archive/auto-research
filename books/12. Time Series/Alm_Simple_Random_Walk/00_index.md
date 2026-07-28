# Alm — Simple Random Walk

**PDF:** `Alm. Simple Random Walk.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| RW empirics | `01_RW_Empirics.ipynb` | Vision trades / BTC+ETH 5m |
| MC paths | `02_Binomial_Path.ipynb` | Vision trades / BTC+ETH 5m |
| QV | `03_Quadratic_Variation.ipynb` | Vision trades / BTC+ETH 5m |
| Increments ACF | `04_ACF.ipynb` | Vision trades / BTC+ETH 5m |
| Distributions | `05_Distribution.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_RW_Empirics.ipynb`** | Discrete RW diagnostics on returns. |
| **`02_Binomial_Path.ipynb`** | Simulated RW/GBM paths. |
| **`03_Quadratic_Variation.ipynb`** | Quadratic variation refinement. |
| **`04_ACF.ipynb`** | Independence of increments. |
| **`05_Distribution.ipynb`** | Increment laws. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
