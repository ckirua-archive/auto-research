# Statistical Arbitrage and Pairs Trading: Review and Outlook (Krauss et al.)

**PDF:** `Statistical_Arbitrage_Pairs_Trading_Strategies_Review_and_Outlook.pdf`

Empirics use **Binance USDM BTCUSDT + ETHUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m**). Crypto is a **proxy** for equity/ETF pair-trading examples — document cointegration / microstructure caveats.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Distance approach (GGR) | `01_Distance_Approach_GGR.ipynb` | Vision trades / 1m BTC+ETH |
| Cointegration approach — EG & Johansen | `02_Cointegration_EG_Johansen.ipynb` | Vision trades / 1m BTC+ETH |
| Time-series approach — OU / state space | `03_TimeSeries_OU_StateSpace.ipynb` | Vision trades / 1m BTC+ETH |
| Stochastic control & optimal thresholds | `04_Stochastic_Control_Optimal_Thresholds.ipynb` | Vision trades / 1m BTC+ETH |
| Other approaches — PCA, ML, copula | `05_Other_PCA_ML_Copula.ipynb` | Vision trades / 1m BTC+ETH |
| Costs & risk notes across approaches | `06_Costs_Risk_Notes.ipynb` | Vision trades / 1m BTC+ETH |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Distance_Approach_GGR.ipynb`** | Normalized-price SSD and z-gap signals on BTC–ETH. |
| **`02_Cointegration_EG_Johansen.ipynb`** | EG + Johansen on BTC–ETH log prices. |
| **`03_TimeSeries_OU_StateSpace.ipynb`** | OU half-life + Kalman hedge residual. |
| **`04_Stochastic_Control_Optimal_Thresholds.ipynb`** | Empirical threshold sweep as a smoke proxy for optimal bounds. |
| **`05_Other_PCA_ML_Copula.ipynb`** | PCA residual s-score + brief copula mispricing on BTC–ETH. |
| **`06_Costs_Risk_Notes.ipynb`** | Cost haircut on a baseline z-score pair. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv` (`smoke=OK`).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT **and** ETHUSDT for pairs
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Do not modify sibling book folders
