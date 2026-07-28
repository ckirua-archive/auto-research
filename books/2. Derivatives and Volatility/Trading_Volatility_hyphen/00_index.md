# Trading Volatility — Colin Bennett (book)

**PDF:** `Trading-Volatility.pdf` (~317 pages; published book: *Trading Volatility, Correlation, Term Structure and Skew*).  
**pypdf status:** text layer OK; PDF bookmarks present; TOC on PDF p.8–9.

Practitioner book (Bennett) on **option directional uses**, **vol / var / gamma swaps**, **why “IV > RV” myths**, **forward starts / vol indices**, **light exotics**, **correlation**, and **skew / term structure**. Empirics: **BTCUSDT**; Vision **trades**; Binance **eapi**; short caches.

> **Near-duplicate note:** sibling `TradingVolatility/` holds the **Santander Apr-2012 research note** with the same subtitle (Bennett & Gil, ~214 pp). Related but distinct from `Santander_Volatility_Trading_Primer_Part_I/`.

---

## Claims map (book → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Implied − realised ≈ carry for δ-hedged options | Ch 2.1 | ATM IV vs trade RV; discrete Δ-hedge |
| Variance (not vol) is the natural measure | Ch 2.2–2.3 | RV² vs σ; 1/K² strip proxy |
| IV usually above subsequent RV (risk premium / overpricing) | Ch 3.1 | Short-window IV − RV |
| √T rule links term structure and skew | Ch 7.2 | eapi term ATM + RR / √τ |
| Sticky-delta vs sticky-strike regimes matter for skew P&L | Ch 7.5 | note + eapi skew snapshot |

---

## Chapter map (PDF page ≈ book page + ~12)

| PDF p. | Chapter |
|---|---|
| 8–9 | Contents |
| ~13 | **Ch 1** Options (directional / overwrite / protection) |
| ~47 | **Ch 2** Volatility trading (δ-hedge, var/vol/gamma swaps) |
| ~85 | **Ch 3** Why everything you know about vol is wrong |
| ~111 | **Ch 4** Forward starting products & vol indices |
| ~145 | **Ch 5** Light exotics |
| ~165 | **Ch 6** Relative value & correlation |
| ~195 | **Ch 7** Skew and term structure trading |
| ~242+ | Appendix (local vol, HV estimators, Greeks, …) |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_iv_rv_carry_delta_hedge.ipynb`** | IV−RV carry; discrete Δ-hedge smoke | Ch 2.1 / 3.1 | trades + eapi |
| **`02_variance_key_strip_proxy.ipynb`** | Var vs vol; 1/K² strip | Ch 2.2–2.3 | trades + eapi |
| **`03_sqrt_time_term_skew.ipynb`** | √T term / skew scaling | Ch 7.2 / 7.4 | eapi |
| `04_call_overwrite_btc.ipynb` *(skipped near-dup → TradingVolatility/01)* | Covered-call yield | Ch 1.4 | eapi |
| `05_sticky_regime_skew.ipynb` **done** | Sticky delta vs strike | Ch 7.5 | eapi + path |
| **`06_forward_start_vol_index.ipynb`** | Forward var additivity; MFIV / vol-index | Ch 4 | eapi term |
| **`07_relative_value_corr.ipynb`** | BTC–ETH ρ; relative IV−RV gaps | Ch 6 | BTC+ETH 1m/eapi |
| `08_light_exotics.ipynb` *(deferred — near-dup barriers in Taleb 04)* | Light exotics | Ch 5 | eapi + path |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Equity / VIX examples are **proxies** — do not invent equity-panel claims
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Skipped near-duplicate: `04_call_overwrite_btc.ipynb` — see `TradingVolatility/01_call_overwrite_yield.ipynb`.
- Added Ch 4 forward-start/vol-index and Ch 6 relative-value/corr (distinct from Santander dispersion NB).
- Deferred Ch 5 light exotics (near-dup Taleb barrier / exotic hedges).
