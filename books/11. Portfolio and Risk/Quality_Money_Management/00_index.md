# Quality Money Management

**PDF:** `Quality Money Management.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Process control charts | `01_Process_Control_Charts.ipynb` | Vision trades / multi-asset 1m |
| Operational risk proxy | `02_Operational_Risk_Proxy.ipynb` | Vision trades / multi-asset 1m |
| Performance benchmarking | `03_Performance_Benchmarking.ipynb` | Vision trades / multi-asset 1m |
| Project risk / overfit | `04_Project_Risk_Overfit.ipynb` | Vision trades / multi-asset 1m |
| Capital / vol budget | `05_Capital_Vol_Budget.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Process_Control_Charts.ipynb`** | Shewhart-style limits on strategy PnL. |
| **`02_Operational_Risk_Proxy.ipynb`** | Drawdown breaches as operational risk events. |
| **`03_Performance_Benchmarking.ipynb`** | Benchmark EW vs systematic sleeve metrics. |
| **`04_Project_Risk_Overfit.ipynb`** | Multiple-testing as project risk in research. |
| **`05_Capital_Vol_Budget.ipynb`** | Vol targeting as capital allocation discipline. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
