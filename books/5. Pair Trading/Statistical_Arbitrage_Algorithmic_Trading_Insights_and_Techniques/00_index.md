# Statistical Arbitrage: Algorithmic Trading Insights and Techniques (Andrew Pole)

**PDF:** `Statistical_Arbitrage_Algorithmic_Trading_Insights_and_Techniques.pdf`

Empirics use **Binance USDM BTCUSDT + ETHUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m**). Crypto is a **proxy** for equity/ETF pair-trading examples — document cointegration / microstructure caveats.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Noise models & identifying pairs | `01_Noise_Models_Identifying_Pairs.ipynb` | Vision trades / 1m BTC+ETH |
| EWMA / factor structural models | `02_EWMA_Factor_Structural_Models.ipynb` | Vision trades / 1m BTC+ETH |
| Law of reversion | `03_Law_of_Reversion.ipynb` | Vision trades / 1m BTC+ETH |
| Interstock volatility & opportunity | `04_Interstock_Vol_Quantify_Opportunity.ipynb` | Vision trades / 1m BTC+ETH |
| Event risk & correlation breakdown | `05_Event_Risk_Correlation_Breakdown.ipynb` | Vision trades / 1m BTC+ETH |
| Costs, impact, black-box execution | `06_Costs_Market_Impact_BlackBoxes.ipynb` | Vision trades / 1m BTC+ETH |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Noise_Models_Identifying_Pairs.ipynb`** | Common-factor vs idiosyncratic residual for BTC–ETH. |
| **`02_EWMA_Factor_Structural_Models.ipynb`** | PCA/factor residual construction on a tiny crypto factor set. |
| **`03_Law_of_Reversion.ipynb`** | Half-life / AR(1) diagnostics on the hedge residual. |
| **`04_Interstock_Vol_Quantify_Opportunity.ipynb`** | Relative-vol and opportunity proxy on BTC–ETH. |
| **`05_Event_Risk_Correlation_Breakdown.ipynb`** | Calm vs stress correlation and residual spikes. |
| **`06_Costs_Market_Impact_BlackBoxes.ipynb`** | Fee+slippage haircut on z-score pairs PnL. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv` (`smoke=OK`).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT **and** ETHUSDT for pairs
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Do not modify sibling book folders
