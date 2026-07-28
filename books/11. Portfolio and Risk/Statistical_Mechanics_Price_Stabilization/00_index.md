# Statistical Mechanics of Price Stabilization and Destabilization

**PDF:** `Statistical mechanics of price stabilization and destabilization.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Order imbalance | `01_Order_Imbalance.ipynb` | Vision trades / multi-asset 1m |
| Impact curve | `02_Impact_Curve.ipynb` | Vision trades / multi-asset 1m |
| Spread / price uncertainty | `03_Spread_Uncertainty.ipynb` | Vision trades / multi-asset 1m |
| Crash / phase transition proxy | `04_Crash_Phase_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Order_Imbalance.ipynb`** | Trade-sign imbalance vs 1m returns. |
| **`02_Impact_Curve.ipynb`** | Return vs imbalance deciles. |
| **`03_Spread_Uncertainty.ipynb`** | Roll spread as intrinsic price uncertainty. |
| **`04_Crash_Phase_Proxy.ipynb`** | Large repricing / crash bars vs momentum horizons. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
