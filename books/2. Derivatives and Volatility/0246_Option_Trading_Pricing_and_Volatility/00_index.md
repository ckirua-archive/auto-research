# Option Trading — Euan Sinclair (Wiley, 2010)

**PDF:** `0246_Option Trading_ Pricing and Volatility Strategies and Techniques.pdf` (321 pages; text layer OK).  
**pypdf status:** bookmarks present; TOC recovered from outlines + Contents.

Empirics use **Binance USDM BTCUSDT** as a 24/7 liquid proxy via `papers/_utils` (prefer Vision `trades`; klines / eapi as needed). Sinclair’s equity/index examples map to crypto with documented caveats.

---

## Claims map (book → research questions)

| Claim / theme | Where in book | Empirical angle (BTCUSDT) |
|---|---|---|
| Arbitrage bounds constrain option prices | Ch 3 | Put–call parity / butterfly bounds on eapi marks |
| BSM greeks drive strategy selection | Ch 5–6 | Δ, Γ, θ, ν on ATM vs wing strikes |
| **Volatility estimation** (historical estimators, forecasting) | **Ch 7** | CC / Parkinson / Garman–Klass RV vs realized |
| **Implied vol curve** shape & dynamics | **Ch 8** | eapi OTM smile, term structure, RR / BF |
| Edge, hedging, sizing | Ch 9 | Discrete hedge cost vs edge proxy |
| Order-book / market-making signals | Ch 10 | Vision trades signed-flow imbalance |
| **Volatility trading** — hedged option P/L | **Ch 11** | Δ-hedged straddle / call P&L on 1m |
| Expiration pinning / pin risk | Ch 12 | Proximity of spot to round strikes near expiry |

---

## Chapter map (TOC)

| Ch | Title | PDF p. (0-index outline) |
|---|---|---|
| 1 | History | 22 |
| 2 | Introduction to Options | 28 |
| 3 | Arbitrage Bounds for Option Prices | 42 |
| 4 | Pricing Models | 62 |
| 5 | Solution of the BSM Equation (Greeks) | 84 |
| 6 | Option Strategies | 110 |
| 7 | **Volatility Estimation** | 138 |
| 8 | **Implied Volatility** | 158 |
| 9 | General Principles of Trading and Hedging | 174 |
| 10 | Market Making Techniques | 186 |
| 11 | **Volatility Trading** | 212 |
| 12 | Expiration Trading | 236 |
| 13 | Risk Management | 248 |
| — | Conclusion / Appendices | 270+ |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary chapters | Data |
|---|---|---|---|
| **`01_volatility_estimation.ipynb`** | Historical vol estimators & short-horizon forecast | Ch 7 | 1m klines |
| **`02_implied_vol_curve.ipynb`** | IV curve, term structure, dynamics sketch | Ch 8 | eapi + 1m RV |
| **`03_vol_trading_hedge_pnl.ipynb`** | Hedged option P/L distribution | Ch 11 | 1m + eapi IV |
| `04_mm_orderflow_edge.ipynb` **done** | Order-book / flow edge | Ch 10 | Vision trades |
| `05_expiration_pin_risk.ipynb` **done** | Pinning near strikes | Ch 12 | 1m near expiry |
| `06_arbitrage_bounds_parity.ipynb` **done** | Put–call / butterfly bounds | Ch 3 | eapi marks |
| **`07_option_strategies_greeks.ipynb`** | Strategy selection via Greeks / payoffs | Ch 5–6 | eapi + BS |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto)
- Do not modify sibling book folders (Natenberg, Taleb, Trading Regime, Vilkov)

## Audit notes (2026-07-28)

- Added `07_option_strategies_greeks.ipynb` for Ch 5–6 (was MISSING / only weakly proxied by hedge PnL).
- Deferred: Ch 9 general hedging depth (overlaps 03), Ch 13 risk-management ops (cap / institutional).
