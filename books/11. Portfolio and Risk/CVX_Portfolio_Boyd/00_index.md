# CVX Portfolio (Boyd et al.)

**PDF:** `cvx_portfolio.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Single-period risk-return | `01_Single_Period_Risk_Return.ipynb` | Vision trades / multi-asset 1m |
| Transaction costs | `02_Transaction_Costs.ipynb` | Vision trades / multi-asset 1m |
| Multi-period smoothing | `03_Multi_Period_Smoothing.ipynb` | Vision trades / multi-asset 1m |
| Risk measures | `04_Risk_Measures.ipynb` | Vision trades / multi-asset 1m |
| Metrics vs benchmark | `05_Metrics_vs_Benchmark.ipynb` | Vision trades / multi-asset 1m |
| Vol-target overlay | `06_Vol_Target_Overlay.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Single_Period_Risk_Return.ipynb`** | Single-period QP with holding constraints. |
| **`02_Transaction_Costs.ipynb`** | Wealth under flat bps TC and turnover. |
| **`03_Multi_Period_Smoothing.ipynb`** | Myopic vs smoothed multi-period trading. |
| **`04_Risk_Measures.ipynb`** | VaR/ES as risk metrics alongside variance. |
| **`05_Metrics_vs_Benchmark.ipynb`** | Absolute vs relative performance metrics. |
| **`06_Vol_Target_Overlay.ipynb`** | Vol targeting as a practical risk constraint. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
