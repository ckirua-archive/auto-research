# Statistical Arbitrage in the U.S. Equities Market (Avellaneda & Lee, 2009)

**PDF:** `AvellanedaLeeStatArb20090616.pdf`

Empirics use **Binance USDM BTCUSDT + ETHUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m**). Crypto is a **proxy** for equity/ETF pair-trading examples — document cointegration / microstructure caveats.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Pairs residual after beta hedge | `01_Pairs_Residual_Beta_Hedge.ipynb` | Vision trades / 1m BTC+ETH |
| PCA factor residuals & s-score | `02_PCA_Factor_Residuals_sScore.ipynb` | Vision trades / 1m BTC+ETH |
| OU modeling of residuals & thresholds | `03_OU_Trading_Signals.ipynb` | Vision trades / 1m BTC+ETH |
| ETF-style factor hedge proxy | `04_ETF_Style_Factor_Hedge.ipynb` | Vision trades / 1m BTC+ETH |
| Trading-time / volume-adjusted signals | `05_Trading_Time_Volume_Signals.ipynb` | Vision trades / 1m BTC+ETH |
| Risk, stress, August-2007-style breakdown | `06_Risk_Stress_Liquidity.ipynb` | Vision trades / 1m BTC+ETH |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Pairs_Residual_Beta_Hedge.ipynb`** | OLS/TLS residual of BTC vs ETH and half-life. |
| **`02_PCA_Factor_Residuals_sScore.ipynb`** | Toy PCA on BTC/ETH/synthetic factor; plot residual s-score. |
| **`03_OU_Trading_Signals.ipynb`** | Estimate half-life and trade z-scores on BTC–ETH residual. |
| **`04_ETF_Style_Factor_Hedge.ipynb`** | Residual vs synthetic ETF-like factor on crypto. |
| **`05_Trading_Time_Volume_Signals.ipynb`** | Compare calendar vs 1/volume z-scores using Vision trades. |
| **`06_Risk_Stress_Liquidity.ipynb`** | Calm vs stress correlation/residual stats on BTC–ETH. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv` (`smoke=OK`).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT **and** ETHUSDT for pairs
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Do not modify sibling book folders
