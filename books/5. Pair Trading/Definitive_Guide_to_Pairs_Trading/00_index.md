# The Definitive Guide to Pairs Trading (Hudson & Thames / ArbitrageLab)

**PDF:** `Definitive+Guide+to+Pairs+Trading.pdf`

Empirics use **Binance USDM BTCUSDT + ETHUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m**). Crypto is a **proxy** for equity/ETF pair-trading examples — document cointegration / microstructure caveats.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Spread construction & cointegration intro | `01_Spread_Construction_Cointegration.ipynb` | Vision trades / 1m BTC+ETH |
| Distance vs cointegration selection | `02_Distance_vs_Coint_Selection.ipynb` | Vision trades / 1m BTC+ETH |
| OU model, half-life, optimal stopping | `03_OU_Optimal_Stopping_HalfLife.ipynb` | Vision trades / 1m BTC+ETH |
| Minimum-profit boundaries & z-score rules | `04_MinProfit_Boundaries_ZScore.ipynb` | Vision trades / 1m BTC+ETH |
| Copula strategies overview | `05_Copula_Pairs_Overview.ipynb` | Vision trades / 1m BTC+ETH |
| Portfolio of pairs & backtest caveats | `06_Portfolio_Sparse_MR_Backtest_Caveats.ipynb` | Vision trades / 1m BTC+ETH |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Spread_Construction_Cointegration.ipynb`** | Build OLS/TLS log spread for BTC–ETH; test cointegration. |
| **`02_Distance_vs_Coint_Selection.ipynb`** | SSD distance screen vs EG cointegration on BTC–ETH. |
| **`03_OU_Optimal_Stopping_HalfLife.ipynb`** | Estimate κ/half-life; sweep entry thresholds. |
| **`04_MinProfit_Boundaries_ZScore.ipynb`** | Z-score strategy with cost-aware threshold sweep. |
| **`05_Copula_Pairs_Overview.ipynb`** | Empirical Gaussian-copula mispricing score on BTC–ETH returns. |
| **`06_Portfolio_Sparse_MR_Backtest_Caveats.ipynb`** | Multi-threshold portfolio book + cost haircut. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv` (`smoke=OK`).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT **and** ETHUSDT for pairs
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Do not modify sibling book folders
