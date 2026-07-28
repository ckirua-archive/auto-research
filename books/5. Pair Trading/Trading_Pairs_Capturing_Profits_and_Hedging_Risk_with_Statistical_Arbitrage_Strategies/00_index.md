# Trading Pairs (Mark Whistler)

**PDF:** `Trading_Pairs_Capturing_Profits_and_Hedging_Risk_with_Statistical_Arbitrage_Strategies.pdf`

Empirics use **Binance USDM BTCUSDT + ETHUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m**). Crypto is a **proxy** for equity/ETF pair-trading examples — document cointegration / microstructure caveats.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
| Spread, differential, and ratio | `01_Spread_Differential_Ratio.ipynb` | Vision trades / 1m BTC+ETH |
| Correlation & beta vs a reference | `02_Correlation_Beta_Indices.ipynb` | Vision trades / 1m BTC+ETH |
| Statistics, z-score, normalized SD | `03_Stats_ZScore_Normalized_SD.ipynb` | Vision trades / 1m BTC+ETH |
| Moving averages & entry/exit | `04_MA_Entry_Exit_Diary_Style.ipynb` | Vision trades / 1m BTC+ETH |
| Money management & risk | `05_Money_Management_Risk.ipynb` | Vision trades / 1m BTC+ETH |
| Volatility & position sizing | `06_Volatility_Position_Sizing.ipynb` | Vision trades / 1m BTC+ETH |

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
| **`01_Spread_Differential_Ratio.ipynb`** | Compare ratio, scaled differential, OLS residual on BTC–ETH. |
| **`02_Correlation_Beta_Indices.ipynb`** | Rolling corr/β between BTC and ETH. |
| **`03_Stats_ZScore_Normalized_SD.ipynb`** | Z-score entry/exit on residual with half-life. |
| **`04_MA_Entry_Exit_Diary_Style.ipynb`** | MA of spread + z-score rules as diary-style system. |
| **`05_Money_Management_Risk.ipynb`** | Vol-targeted sizing vs fixed size on the residual. |
| **`06_Volatility_Position_Sizing.ipynb`** | Vol targeting + cost-aware PnL on BTC–ETH. |

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv` (`smoke=OK`).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT **and** ETHUSDT for pairs
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Do not modify sibling book folders
