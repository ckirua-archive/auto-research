# Financial Markets and Trading (Schmidt)

**PDF:** `Financial Markets and Trading An Introduction to Market Microstructure and Trading Strategies (Anatoly B. Schmidt) (z-lib.org).pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Roll spread / microstructure | `01_Roll_Spread_Microstructure.ipynb` | Vision trades / multi-asset 1m |
| Return distributions | `02_Return_Distributions.ipynb` | Vision trades / multi-asset 1m |
| Realized volatility | `03_Realized_Volatility.ipynb` | Vision trades / multi-asset 1m |
| Pairs / arbitrage | `04_Pairs_Arbitrage.ipynb` | Vision trades / multi-asset 1m |
| Technical mom / rev | `05_Technical_Mom_Rev.ipynb` | Vision trades / multi-asset 1m |
| Backtest / resampling pitfalls | `06_Backtest_Resampling.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Roll_Spread_Microstructure.ipynb`** | Roll effective spread from Vision trades. |
| **`02_Return_Distributions.ipynb`** | Hist vs Gaussian VaR/ES on BTC and EW portfolio. |
| **`03_Realized_Volatility.ipynb`** | RV estimation and vol targeting. |
| **`04_Pairs_Arbitrage.ipynb`** | BTC–ETH residual z-score trading toy. |
| **`05_Technical_Mom_Rev.ipynb`** | Momentum sleeve vs EW performance metrics. |
| **`06_Backtest_Resampling.ipynb`** | IS/OOS random rules and lookahead cheat. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
