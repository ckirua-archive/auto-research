# Volatility Trading — Bennett & Gil (Santander, Apr 2012)

**PDF:** `TradingVolatility.pdf` (~214 pages; Equity Derivatives Europe research note, Madrid 16 Apr 2012).  
**Subtitle:** *Trading Volatility, Correlation, Term Structure and Skew*.  
**pypdf status:** text layer OK; bookmarks present; Contents on PDF p.2.

Santander note covering **directional vol** (overwrite / protection), **vol & correlation products**, **opportunities / myths**, **forward starts**, **light exotics**, and **skew / term structure**. Empirics: **BTCUSDT**; Vision **trades**; Binance **eapi**; short caches.

> **Near-duplicate note:** sibling `Trading_Volatility_hyphen/` is the **published book** version of the same Bennett material (~317 pp, hyphenated filename). Distinct from `Santander_Volatility_Trading_Primer_Part_I/` (shorter Part I primer).

---

## Claims map (note → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Call overwriting profits from overpriced IV; short maturity, slightly OTM | Directional / call overwriting | Short-call vs path; eapi OTM mark |
| Variance is the key; vol is √var | Vol & corr trading | RV² vs σ convexity |
| Long vol is a poor equity hedge | Opportunities / myths | Spot–vol co-move on trade path |
| √T links term structure & skew | Skew / term structure | eapi ATM term + RR |
| Dispersion / corr < 1 (equity) | Correlation trading | crypto: BTC path only note — skip ETH here |

---

## Section map (note)

| Block | Title | PDF p. (approx) |
|---|---|---|
| — | Executive summary | 2–8 |
| 1 | Directional volatility trading | ~9–36 |
| 2 | Volatility and correlation trading | ~37–90 |
| 3 | Opportunities, imbalances and myths | ~91+ |
| 4 | Forward starting products | mid |
| 5 | Light exotics | mid |
| 6 | Skew and term structure | late |
| — | Appendix | end |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_call_overwrite_yield.ipynb`** | Covered-call / overwrite proxy | Call overwriting | trades + eapi |
| **`02_iv_overpricing_rv.ipynb`** | IV vs subsequent RV | Vol trading / myths | trades + eapi |
| **`03_term_structure_sqrt_t.ipynb`** | ATM term structure vs √T | Skew / term | eapi |
| `04_protection_collar_cost.ipynb` **done** | Put / collar cost | Protection | eapi |
| `05_var_vs_vol_convexity.ipynb` **done** | √ convexity | Variance is the key | 1m |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Equity / structured-product flow examples are **proxies**
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Coverage OK for directional / myths / term / protection / var–vol.
- Deferred forward-starts & light exotics → see sibling `Trading_Volatility_hyphen/06_forward_start_vol_index.ipynb` (and Taleb barriers); avoid cloning identical NBs.
