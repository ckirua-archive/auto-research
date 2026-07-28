# Trading Regime Analysis — The Probability of Volatility

**Murray Gunn** (Wiley Trading, 2009) · 441 PDF pages · colocated PDF:
`0538_Trading_Regime_Analysis_The_Probability_of_Volatility.pdf`

Deep-research workspace: **Rich Focus+Extract** notebooks on **BTCUSDT**
(Binance USDM Vision `trades` / `1m` via `papers/_utils`; **eapi** Europeans OK).
Not a page-by-page rewrite — each notebook maps a *claim cluster* to runnable empirics.

---

## Book arc (claims map)

| Part | Chapters | Core claim |
|---|---|---|
| **I Supply & Demand** | 1–3 | There is **no holy grail**; markets alternate **trending vs range** regimes driven by supply/demand imbalance. **Volatility** is multi-defined (HV stdev of returns, IV, “up-and-down” intuition) — and the intuitive “choppy = high vol” reading is often **wrong**: ranges often show **falling** HV; breakouts / trends often follow **low** compression. |
| **II Existing TRA** | 4–16 | Classical TA tools are reframed as **regime detectors**, not predictors of direction: patterns, candles, volume, prior H/L, Elliott, MA envelopes, **Bollinger Band Width**, **ADX**, PnF, ROC/divergence, Williams %R, **Donchian**, plus a nod to quants. After **range contraction → range expansion**. |
| **III Further ideas** | 17–21 | Options surface as regime evidence: **IV curves**, **vol smile / VSI**, MATE, trend-follower performance, and Gunn’s **Trading Regime Indicator (TRI)** = SD vs its MA (signed gap → trend vs range; ±50% extremes). |
| **IV Combining & using** | 22–26 | **Eclectic** stacking of indicators; applications for traders/investors (incl. **long/short strangle** as pure regime/vol plays); economists/fundamentalists; case studies; still no holy grail. Appendices: time fractals, trend lines. |

### Gunn’s operational thesis (repeated)

1. **Regime first, direction second** — allocate to trend-following vs mean-reversion / short-vol only when the probability of that regime is elevated.
2. **Probability, never certainty** — every indicator lags and false-signals; use extremity + confluence.
3. **Absolute vol** (will the underlying be more/less volatile?) matters more for TRA than relative IV−RV value trades (though IV level still informs Part III).
4. **Fractals** — same regime logic on hourly → weekly → multi-year clocks.

---

## TOC (from PDF Contents, book pagination)

| Book pp. | Section |
|---|---|
| ix / xiii | Foreword / Acknowledgements |
| **PART I** | **Supply and Demand** |
| 3 | 1 There is NO Holy Grail |
| 19 | 2 The “Nature” of Markets |
| 43 | 3 Volatility Defined |
| **PART II** | **Existing Trading Regime Analysis** |
| 79 | 4 Orthodox Pattern Recognition |
| 129 | 5 Japanese Candlesticks |
| 143 | 6 Volume Considerations |
| 151 | 7 Previous Highs and Lows |
| 161 | 8 Elliott Wave Principle |
| 179 | 9 Moving Average Envelopes |
| 185 | 10 Bollinger Band Width |
| 193 | 11 The ADX |
| 199 | 12 Point and Figure Charts |
| 207 | 13 Rate of Change and Divergence |
| 219 | 14 Williams %R |
| 225 | 15 Donchian Channels |
| 239 | 16 A Nod to the Quants |
| **PART III** | **Further Ideas for Trading Regime Analysis** |
| 253 | 17 Implied Volatility Curves |
| 261 | 18 The Volatility Smile |
| 275 | 19 My MATE |
| 281 | 20 Trend-Following Performance Indicator |
| 291 | 21 Trading Regime Indicator |
| **PART IV** | **Combining and Using Trading Regime Analysis** |
| 299 | 22 An Eclectic Approach |
| 309 | 23 Applications for Traders and Investors |
| 359 | 24 TRA for Economists and Fundamentalists |
| 365 | 25 Case Studies |
| 389 | 26 There is Still No Holy Grail |
| 395–411 | Appendices 1–3 (time fractals / supply–demand index; why trend lines work; examples) |
| 417 / 419 | References / Index |

PDF page ≈ book page + ~14 (front matter); no embedded outline bookmarks.

---

## Planned notebooks

| # | Notebook | Theme | Book anchors | Status |
|---|---|---|---|---|
| 00 | `00_index.md` | TOC + claims + plan | — | **done** |
| 01 | `01_Regime_Detection_Basics.ipynb` | BB Width, ADX, Donchian, TRI on BTCUSDT | Ch 10–11, 15, 21 | **smoke** |
| 02 | `02_Probability_of_Volatility_RV_Distribution.ipynb` | HV definition, RV distribution / clustering, range≠high-vol paradox | Ch 3 (+ VIX-style clustering fig) | **smoke** |
| 03 | `03_Trading_Rules_Under_Regimes.ipynb` | Regime-conditioned long/short vol (strangle logic) + eapi ATM IV | Ch 17–18, 22–23 | **smoke** |
| 04 | `04_pattern_breakout_fractals.ipynb` | Pattern / breakout fractals | Ch 4, App 1 | **done** |
| 05 | `05_smile_vsi_proxy.ipynb` | Smile / VSI proxy on eapi strip | Ch 18 | **done** |
| 06 | `06_eclectic_confluence.ipynb` | Eclectic confluence scorecard | Ch 22, 25 | **done** |
| 07 | *(deferred)* Trend-follower performance vs regime | Ch 20 | deferred (cap) |

### Empiric conventions (all notebooks)

- Symbol: **BTCUSDT** USDM; annualize **365** (crypto 24/7; Gunn’s equity examples use 252).
- Data: prefer Vision **`trades`** → 1m last; fall back / extend with cached **`1m` klines** under `data/`.
- Options: **eapi** mark IVs when live/cache available; never block the notebook if eapi is down.
- Smoke: short `LOOKBACK_DAYS` for trades; use longer 1m cache when present.

---

## Workspace tree (target)

```
0538_Trading_Regime_Analysis_The_Probability_of_Volatility/
  0538_Trading_Regime_Analysis_The_Probability_of_Volatility.pdf
  00_index.md
  01_Regime_Detection_Basics.ipynb
  02_Probability_of_Volatility_RV_Distribution.ipynb
  03_Trading_Rules_Under_Regimes.ipynb
```

## Audit notes (2026-07-27)

- Deferred (cap): `07` trend-follower performance vs regime — optional later.

## Audit notes (2026-07-28)

- Reconfirmed: Parts I–IV themes covered by 01–06 (regime detectors, RV distribution, regime trades, fractals, smile/VSI, confluence).
- Deferred (cap): Ch 20 trend-follower performance notebook.
