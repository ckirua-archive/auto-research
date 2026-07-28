# Handbook of Markov Chain Monte Carlo

**PDF:** `(Handbooks of Modern Statistical Methods) Steve Brooks, Andrew Gelman, Galin L. Jones, Xiao-Li Meng - Handbook of Markov Chain Monte Carlo-Chapman & Hall_CRC (2011).pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Markov chains | `01_Markov_Chain.ipynb` | Vision trades / BTC+ETH 5m |
| Monte Carlo | `02_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| Regimes | `03_Regimes_Bayesian_Proxy.ipynb` | Vision trades / BTC+ETH 5m |
| Likelihood | `04_GARCH_Likelihood.ipynb` | Vision trades / BTC+ETH 5m |
| Cointegration | `05_Cointegration.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Markov_Chain.ipynb`** | Empirical transition P. |
| **`02_Monte_Carlo.ipynb`** | MC pricing smoke. |
| **`03_Regimes_Bayesian_Proxy.ipynb`** | Regime inference proxy. |
| **`04_GARCH_Likelihood.ipynb`** | GARCH MLE as sampling target. |
| **`05_Cointegration.ipynb`** | Pairs parameters. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
