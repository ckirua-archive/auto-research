# Aldous — Prediction Markets, Fair Games and Martingales

**PDF:** `Aldous. Prediction markets, fair games and martingales.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Martingale tests | `01_Martingale_Tests.ipynb` | Vision trades / BTC+ETH 5m |
| Random walk | `02_Random_Walk.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast eval | `03_Forecast_Eval.ipynb` | Vision trades / BTC+ETH 5m |
| Regimes | `04_Regimes.ipynb` | Vision trades / BTC+ETH 5m |
| Belief update | `05_Kalman_Belief.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Martingale_Tests.ipynb`** | MDH regressions on BTC. |
| **`02_Random_Walk.ipynb`** | Variance ratios. |
| **`03_Forecast_Eval.ipynb`** | Skill vs martingale null. |
| **`04_Regimes.ipynb`** | When fair-game fails by regime. |
| **`05_Kalman_Belief.ipynb`** | Kalman as sequential belief update. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
