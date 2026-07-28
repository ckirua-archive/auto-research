# Santander Volatility Trading Primer Part I — Bennett & Gil (2012/2013)

**PDF:** `Santander-Volatility-Trading-Primer-Part-I-1.pdf` (~118 pages; Equity Derivatives Europe).  
**pypdf status:** text layer mostly OK (a few pages fail `/DescendantFonts`); TOC from bookmarks + Contents (p.1–2).

Santander primer on **trading volatility, correlation, term structure and skew** (Colin Bennett / Miguel Gil). Part I focus here: directional vol practice, **delta-hedged** option vol P&L, **variance vs volatility**, and **correlation / dispersion**. Empirics: **BTCUSDT** (+ **ETHUSDT** for dispersion); Vision **trades**; Binance **eapi** marks; short caches.

---

## Claims map (primer → research questions)

| Claim / theme | Where | Empirical angle (crypto) |
|---|---|---|
| Delta-hedging isolates vol; P&L ≈ f(IV − RV) | Vol trading using options (~p.41–45) | Discrete Δ-hedge ATM vs realised |
| **Variance** is the natural deviation measure; vol is √var | Variance is the key (~p.49–52) | RV² vs σ; convexity of √ |
| Var / vol / gamma swaps give pure vol exposure | Vol, var & gamma swaps (~p.52–58) | Proxy fair var from eapi strip |
| Index vol < weighted single-stock vol via corr < 1 | Correlation trading (~p.69–72) | BTC–ETH realised ρ; “index” = equal basket |
| Dispersion = short index IV / long single-stock IV | Dispersion (~p.77–81) | BTC IV vs ETH IV vs basket IV |

---

## Section map (Part I–relevant)

| Block | Title | PDF p. (book ≈) |
|---|---|---|
| — | Executive summary | 2–10 |
| Ch.1 | Directional volatility trading | 11–38 |
| Ch.2 | Volatility and correlation trading | 39–88 |
| — | Variance is the key / var–vol–gamma swaps | 49–65 |
| — | Correlation / dispersion / baskets | 69–83 |
| (later) | Vol indices, forward starts, skew, appendix | 89+ |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_delta_hedge_rv_vs_iv.ipynb`** | Discrete Δ-hedge; IV−RV P&L | Vol trading / δ-hedge | trades + eapi ATM |
| **`02_variance_key_not_volatility.ipynb`** | Var vs vol; √ convexity; strip proxy | Variance is the key | 1m + eapi |
| **`03_btc_eth_dispersion_corr.ipynb`** | Realised ρ; basket vs singles; dispersion | Correlation / dispersion | BTC+ETH trades/eapi |
| `04_call_overwrite_yield.ipynb` *(skipped near-dup → TradingVolatility/01)* | Covered-call yield proxy | Call overwriting | eapi |
| `05_var_swap_vs_atm.ipynb` **done** | Fair var vs ATM | Var swaps | eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; fall back / extend with cached `data/BTCUSDT_*`; on miss download **≤1–3 days**
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Coverage OK for δ-hedge / variance-key / dispersion / var-vs-ATM.
- Near-dup overwrite remains skipped → `TradingVolatility/01`.
- Prior: skipped `04_call_overwrite_yield.ipynb` as near-dup of TradingVolatility/01.
