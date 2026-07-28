# Tijms — First Course in Stochastic Models

**PDF:** `tijms_h_c_a_first_course_in_stochastic_models.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Markov | `01_Markov.ipynb` | Vision trades / BTC+ETH 5m |
| RW | `02_RW.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `03_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| Regimes | `04_Regimes.ipynb` | Vision trades / BTC+ETH 5m |
| Forecast | `05_Forecast.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Markov.ipynb`** | Empirical P. |
| **`02_RW.ipynb`** | VR. |
| **`03_Monte_Carlo.ipynb`** | MC scenarios. |
| **`04_Regimes.ipynb`** | Regime proxy. |
| **`05_Forecast.ipynb`** | Predictive eval. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
