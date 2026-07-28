# Fama — Random Walks in Stock-Market Prices

**PDF:** `Fama. Random Walks in Stock-Market Prices.PDF`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Variance ratio | `01_Variance_Ratio.ipynb` | Vision trades / BTC+ETH 5m |
| Return ACF | `02_Return_ACF.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale difference | `03_Martingale_Diff.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast skill | `04_Forecast_Skill.ipynb` | Vision trades / BTC+ETH 5m |
| Distributions | `05_Distribution.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Variance_Ratio.ipynb`** | Lo-MacKinlay-style VR on BTC. |
| **`02_Return_ACF.ipynb`** | Serial correlation tests. |
| **`03_Martingale_Diff.ipynb`** | Predictability regression. |
| **`04_Forecast_Skill.ipynb`** | Can charts beat zero forecast? |
| **`05_Distribution.ipynb`** | Return distribution vs Normal. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
