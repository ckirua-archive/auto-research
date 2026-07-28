# Ross — Introduction to Probability Models

**PDF:** `ross_s_m_introduction_to_probability_models.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Distributions | `01_Distributional.ipynb` | Vision trades / BTC+ETH 5m |
| Markov | `02_Markov.ipynb` | Vision trades / BTC+ETH 5m |
| Random walk | `03_RW.ipynb` | Vision trades / BTC+ETH 5m |
| Durations | `04_Poisson_Duration.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `05_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |
| Stationarity | `06_Stationarity.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Distributional.ipynb`** | Return laws. |
| **`02_Markov.ipynb`** | Discrete states. |
| **`03_RW.ipynb`** | VR. |
| **`04_Poisson_Duration.ipynb`** | Trade durations. |
| **`05_Monte_Carlo.ipynb`** | Simulation. |
| **`06_Stationarity.ipynb`** | Stationarity. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
