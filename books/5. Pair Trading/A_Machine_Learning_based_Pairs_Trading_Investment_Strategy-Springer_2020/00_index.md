# A Machine Learning based Pairs Trading Investment Strategy (Sarmento & Horta, Springer 2020)

**PDF:** `A_Machine_Learning_based_Pairs_Trading_Investment_Strategy-Springer_2020.pdf`

Empirics use **Binance USDM BTCUSDT + ETHUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m**). Crypto is a **proxy** for equity/ETF pair-trading examples — document cointegration / microstructure caveats.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Mean-reversion diagnostics — ADF, Hurst, half-life | `01_MeanReversion_ADF_Hurst_HalfLife.ipynb` | Vision trades / 1m BTC+ETH |
| Pairs selection — distance, correlation, cointegration | `02_Distance_Correlation_Coint_Selection.ipynb` | Vision trades / 1m BTC+ETH |
| Threshold trading model — z-score entry/exit | `03_Threshold_ZScore_Trading.ipynb` | Vision trades / 1m BTC+ETH |
| Unsupervised pairs search — clustering features | `04_Clustering_OPTICS_Pairs_Search.ipynb` | Vision trades / 1m BTC+ETH |
| Forecast-based trading — AR/ANN gate | `05_Forecast_ARMA_Gated_Trading.ipynb` | Vision trades / 1m BTC+ETH |
| Costs, portfolio construction, Sharpe/DD | `06_TransactionCosts_Portfolio_Metrics.ipynb` | Vision trades / 1m BTC+ETH |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_MeanReversion_ADF_Hurst_HalfLife.ipynb`** | Compute ADF/Hurst/half-life on BTC–ETH OLS residual. |
| **`02_Distance_Correlation_Coint_Selection.ipynb`** | Compare SSD, correlation, and Engle–Granger on BTC–ETH. |
| **`03_Threshold_ZScore_Trading.ipynb`** | Implement ±2σ entry / 0.5σ exit on the hedge residual. |
| **`04_Clustering_OPTICS_Pairs_Search.ipynb`** | Feature-space clustering on synthetic crypto universe around BTC/ETH. |
| **`05_Forecast_ARMA_Gated_Trading.ipynb`** | AR(1) one-step forecast gate vs naive mean-reversion. |
| **`06_TransactionCosts_Portfolio_Metrics.ipynb`** | Apply fee+slippage proxy and compare rule variants. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv` (`smoke=OK`).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT **and** ETHUSDT for pairs
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Do not modify sibling book folders
