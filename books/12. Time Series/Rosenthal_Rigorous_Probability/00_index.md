# Rosenthal — Rigorous Probability Theory

**PDF:** `Rosenthal. A first look at rigorous probability theory.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Distributions | `01_Distributions.ipynb` | Vision trades / BTC+ETH 5m |
| LLN/CLT | `02_LLN_CLT_Proxy.ipynb` | Vision trades / BTC+ETH 5m |
| Martingale | `03_Martingale.ipynb` | Vision trades / BTC+ETH 5m |
| RW | `04_RW.ipynb` | Vision trades / BTC+ETH 5m |
| MC | `05_Monte_Carlo.ipynb` | Vision trades / BTC+ETH 5m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Distributions.ipynb`** | Empirical laws. |
| **`02_LLN_CLT_Proxy.ipynb`** | Normalized sums of returns. |
| **`03_Martingale.ipynb`** | MDH. |
| **`04_RW.ipynb`** | VR. |
| **`05_Monte_Carlo.ipynb`** | Sampling. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
