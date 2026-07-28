# Bayesian Markov Regime-Switching Cointegration

**PDF:** `Bayesian_Markov_Regime-Switching_Models_for_Cointe.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Cointegration | `01_Cointegration_Spread.ipynb` | Vision trades / BTC+ETH 5m |
| Regimes | `02_Regimes_Vol.ipynb` | Vision trades / BTC+ETH 5m |
| Markov P | `03_Markov_Transitions.ipynb` | Vision trades / BTC+ETH 5m |
| TV hedge | `04_Kalman_TV_Beta.ipynb` | Vision trades / BTC+ETH 5m |
| Breaks | `05_Breaks.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Cointegration_Spread.ipynb`** | EG cointegration BTC–ETH. |
| **`02_Regimes_Vol.ipynb`** | Two-regime vol Markov proxy. |
| **`03_Markov_Transitions.ipynb`** | Transition matrix on quantized returns. |
| **`04_Kalman_TV_Beta.ipynb`** | Time-varying hedge ratio. |
| **`05_Breaks.ipynb`** | Break diagnostics on spread/returns. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
