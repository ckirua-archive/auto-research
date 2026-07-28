# Option Volatility & Pricing — Sheldon Natenberg (2nd ed.)

Deep-research **Focus+Extract** set for *Option Volatility and Pricing: Advanced Trading Strategies and Techniques* (McGraw-Hill, 2nd ed., ~588 pp., 25 chapters).

**PDF (in this folder):** [`025_Option_Volatility_Sheldon_Natenberg.pdf`](025_Option_Volatility_Sheldon_Natenberg.pdf)

Empirics use **Binance USDM BTCUSDT** (Vision `1m` / trades caches via `papers/_utils`) and **eapi** European option marks. Natenberg’s examples are equity/index/futures options on exchange calendars; notebooks document the crypto translation (365d annualization, European eapi, no cash dividend).

---

## Book arc (TOC → parts)

| Part | Chapters | Theme |
|------|----------|--------|
| Contracts & forwards | Ch 1–4 | Financial contracts, forward pricing, option terminology, expiration P/L |
| Theoretical pricing & vol | Ch 5–6, 18–19 | Probability / BS / binomial; volatility as σ of the return distribution |
| Risk & dynamic hedging | Ch 7–9 | Greeks I–II, dynamic hedging / gamma rent |
| Spreading | Ch 10–14 | Intro spreads; vol spreads; bull/bear; risk considerations; synthetics |
| Arbitrage & exercise | Ch 15–16 | Option arbitrage; early exercise of American options |
| Hedging & markets | Ch 17, 22 | Protective hedges; stock-index futures/options |
| Vol revisited & position | Ch 20–21 | HV / IV / forward vol; complex position analysis |
| Model vs world | Ch 23–25 | Model weaknesses; volatility skews; volatility contracts |

---

## Notebook index

| Notebook | Focus chapters | What it extracts |
|----------|----------------|------------------|
| [`01_Vol_Basics_HV_IV_Greeks.ipynb`](01_Vol_Basics_HV_IV_Greeks.ipynb) | Ch 5–9, 18, 20 | Theoretical value / fair vol; HV vs IV; ATM Greeks |
| [`02_Spreads_Verticals_Butterflies_Condors.ipynb`](02_Spreads_Verticals_Butterflies_Condors.ipynb) | Ch 10–12, 14 | Vertical / butterfly / condor / diagonal; expiry P/L |
| [`03_Position_Greeks_and_Risk.ipynb`](03_Position_Greeks_and_Risk.ipynb) | Ch 7–9, 13, 21 | Multi-leg position Greeks; what-if spot/vol shocks |
| [`04_Volatility_Trading_Straddle_Pnl.ipynb`](04_Volatility_Trading_Straddle_Pnl.ipynb) | Ch 8, 11, 20 | Long/short vol via straddles; P/L ≈ f(realized − implied) |
| [`05_Skew_RR_BF_Term_Structure.ipynb`](05_Skew_RR_BF_Term_Structure.ipynb) | Ch 20, 23–25 | Smile / 25Δ RR / fly; term structure & forward vol |
| [`06_Exercise_Futures_Style_Carry.ipynb`](06_Exercise_Futures_Style_Carry.ipynb) | Ch 2, 15–16 | American vs European early-exercise intuition; q≈r futures-style |

Legacy stub (redirect only): `025_Option_Volatility_Sheldon_Natenberg.ipynb` — use numbered notebooks 01–06.

---

## Core claims (grounded in book TOC / openings)

1. **Volatility is market speed** (Ch 6): annualized standard deviation of the (log) return distribution; scales with √time.
2. **Theoretical value** (Ch 5, 18–19): expected payoff under a pricing model (BS / binomial); inputs include vol, rates, dividends / carry.
3. **Greeks** (Ch 7–9): Δ, Γ, Θ, Vega, Rho measure how value changes; positive Γ pairs with negative Θ (“gamma rent”).
4. **Spreads** (Ch 10–14): isolate directional vs vol vs time views — verticals, straddles/strangles, butterflies/condors, calendars/diagonals, synthetics.
5. **HV ≠ IV** (Ch 20): historical vol from past prices; implied vol is the market’s consensus input; forward vol compares tenors.
6. **Skew** (Ch 23–24): constant-vol BS fails across strikes; RR / butterflies trade skewness / kurtosis views.
7. **Early exercise** (Ch 16): American > European only when dividends / interest make holding the underlying advantageous; futures-style often differs from stock-style.
8. **Position analysis** (Ch 13, 21): complex books need scenario P/L (spot ±σ, vol shock), not single-Greek glance.
9. **Vol contracts** (Ch 25): realized- and implied-vol products avoid pure dynamic-hedge path risk — crypto has no listed VIX; eapi strip is a proxy only.

---

## Shared empiric conventions

- **Underlying:** BTCUSDT USDM; prefer cached `data/BTCUSDT_1m_*.parquet` (Vision); short `LOOKBACK_DAYS` for smoke.
- **Options:** Binance **eapi** European marks (live or cached parquet).
- **Rates / carry:** stock-style `q=0` vs futures-style `q≈r` contrasted in notebook 06.
- **Do not invent claims** not in Natenberg; crypto is a **proxy market**.

## Remaining gaps vs full 25 chapters

Not yet dedicated notebooks: Ch 1 settlement / market integrity detail; Ch 17 portfolio insurance / collars depth; Ch 19 full CRR American tree with discrete dividends; Ch 22 index futures basis empirics; Ch 25 listed variance/VIX replication. Covered lightly inside 01–06 where they feed the Focus.

## Audit notes (2026-07-27)

- Legacy monolith stub rewritten as redirect-only; topic coverage is 01–06.
- Remaining chapter gaps (Ch 17/19/22/25 depth) intentionally not expanded past 6 NBs.

## Audit notes (2026-07-28)

- Reconfirmed: 01–06 cover HV/IV/Greeks, spreads, position risk, straddle vol PnL, skew/term, exercise/carry — enough vs 25-ch TOC within cap.
- Still intentionally not expanded: Ch 17/19/22/25 depth (portfolio insurance / full American CRR / index basis / listed variance).
