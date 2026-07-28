# Handbook of Quantitative Finance and Risk Management

**PDF:** `Handbook of Quantitative Finance and Risk Management, v. 1&2.pdf`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Markowitz portfolio theory | `01_Markowitz_Portfolio_Theory.ipynb` | Vision trades / multi-asset 1m |
| CAPM beta proxy | `02_CAPM_Beta_Proxy.ipynb` | Vision trades / multi-asset 1m |
| APT / PCA factors | `03_APT_PCA_Factors.ipynb` | Vision trades / multi-asset 1m |
| VaR risk management | `04_VaR_Risk_Management.ipynb` | Vision trades / multi-asset 1m |
| Option valuation MC | `05_Option_Valuation_MC.ipynb` | Vision trades / multi-asset 1m |
| Futures hedging proxy | `06_Futures_Hedging_Proxy.ipynb` | Vision trades / multi-asset 1m |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Markowitz_Portfolio_Theory.ipynb`** | Efficient frontier, GMV, max-Sharpe proxy. |
| **`02_CAPM_Beta_Proxy.ipynb`** | Market beta and systematic vs specific risk. |
| **`03_APT_PCA_Factors.ipynb`** | Statistical APT factors via SVD. |
| **`04_VaR_Risk_Management.ipynb`** | Historical and Gaussian VaR/ES. |
| **`05_Option_Valuation_MC.ipynb`** | MC vs BS call/put on BTC RV. |
| **`06_Futures_Hedging_Proxy.ipynb`** | Stacked futures hedge P&L and drawdown. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
