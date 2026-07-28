# The Second Leg Down — Hari Krishnan (Wiley Finance, 2017)

**PDF:** `The Second Leg Down Strategies for Profiting after a Market Sell-Off.pdf` (201 pp.; Wiley Finance).  
**pypdf status:** text layer OK; bookmarks empty — TOC from Contents pages (PDF ~5–8); body page ≈ book page + ~14.

Book on **hedging / profiting after a market sell-off**: “safe” haven failures, options structures (1×2 ratios, wing hedges), VIX-style convexity, trend-following as crisis alpha, and post-drop offensive tactics. Empirics: **BTCUSDT** (ETH for relative/spread contexts); Vision **trades**; **eapi** for skew / OTM puts; short caches. Equity/VIX examples → **crypto proxy** (document translation).

---

## Claims map (book → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Second leg down: “safe” assets / crowded hedges fail in liquidation | Ch 2 | BTC drawdown legs; corr break with ETH |
| Skew steepens in fear; OTM puts reprice convexly | Ch 3–4 | eapi put IV by delta / moneyness |
| Short 1×2 put ratio: cheap wing convexity financed by nearer put | Ch 4 | Construct 25Δ/10Δ-ish put ratio from eapi |
| Trend following as portfolio protection when IV already rich | Ch 6 | Simple TSMOM after drawdown trigger |
| Post-drop: sell put spreads / buy vol decay once panic peaks | Ch 7 | Conditional short-put-spread proxy after −X% day |

---

## Chapter map (PDF page ≈ book page + ~14)

| PDF p. | Chapter |
|---|---|
| 5–8 | Contents |
| ~9–14 | Prefaces / author |
| ~15 | **Ch 1** Introduction (book p. 1) |
| ~28 | **Ch 2** “Safe” havens and the Second Leg Down (p. 14) |
| ~43 | **Ch 3** An Overview of Options Strategies (p. 29) |
| ~82 | **Ch 4** Hedging the Wings (p. 68) |
| ~124 | **Ch 5** The Long and the Short of It (p. 110) |
| ~142 | **Ch 6** Trend Following as Portfolio Protection (p. 128) |
| ~158 | **Ch 7** Strategies for Taking Advantage of a Market Drop (p. 144) |
| ~173 | **Ch 8** Flash Crashes, Crises, Limits of Prediction (p. 159) |
| ~185+ | Glossary / refs / index |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_second_leg_drawdown_btc.ipynb`** | Multi-leg drawdowns; ETH corr break in stress | Ch 1–2 | Vision trades + 1m BTC/ETH |
| **`02_wing_hedge_1x2_eapi.ipynb`** | Put skew + short 1×2 ratio mark proxy | Ch 3–4 | eapi marks |
| **`03_trend_follow_after_selloff.ipynb`** | TSMOM / crisis-alpha smoke after sell-off | Ch 6–7 | trades + 1m |
| `04_vix_proxy_term_structure.ipynb` **done** | Crypto IV term / calendar after spike | Ch 4, 7 | eapi |
| `05_put_spread_post_panic.ipynb` **done** | Sell put spreads conditional on RV peak | Ch 7 | longer window |
| **`06_long_short_convexity.ipynb`** | Long vs short put convexity after sell-off | Ch 5 | eapi + path |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Equity/VIX claims → crypto **proxy**; do not invent equity-panel results
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Added `06_long_short_convexity.ipynb` for Ch 5 (was MISSING).
- Deferred: Ch 8 flash-crash epistemology (narrative; thin empirics on smoke window).
