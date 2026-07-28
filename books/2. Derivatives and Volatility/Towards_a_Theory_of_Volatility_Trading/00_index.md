# Towards a Theory of Volatility Trading — Carr & Madan

**PDF:** `Towards a Theory of Volatility Trading.pdf` (~30 pages; Peter Carr / Dilip Madan; talk/overheads).  
**pypdf status:** text layer present but heavily spaced / TeX-encoded glyphs; TOC from slide titles (no PDF bookmarks).

Theory of **three ways to trade vol**: (1) static option positions, (2) delta-hedged options, (3) volatility / variance contracts. Empirics: **BTCUSDT**; Vision **trades**; Binance **eapi** marks; short caches.

---

## Claims map (talk → research questions)

| Claim / theme | Where (PDF p.) | Empirical angle (BTCUSDT) |
|---|---|---|
| ATM straddle loses vol sensitivity as spot moves | Part I ~p.3–7 | Static ATM straddle gamma vs spot path |
| Twice-diff payoffs span via continuum of puts/calls; quadratic → terminal variance | Spanning / Var ~p.4–6 | Discrete OTM strip proxy of Var(F_T) from eapi |
| δ-hedge P&L = ∫½ F² Γ (σ_h² − σ_t²) dt | Part II ~p.11–12 | Discrete Δ-hedge ATM; IV²−RV² vs mark P&L |
| Log contract + dynamic futures → future quadratic variation | Part III ~p.13–18 | Log-payoff strip + path RV |
| Corridor / local variance via trimmed log + calendar straddles | ~p.20–27 | Corridor RV vs full-path RV; ATM calendar proxy |

---

## Section map

| Block | Title | PDF p. |
|---|---|---|
| Intro | Three methods for trading vol | 1 |
| Part I | Static positions in options / spanning / terminal variance | 2–7 |
| Part II | Delta-hedging (constant vol & stochastic vol P&L) | 8–12 |
| Part III | Volatility contracts (log, corridor, strike-local) | 13–25 |
| Part IV | Link to Dupire / Derman–Kani–Kamal local variance | 26–28 |
| — | Summary / bibliography | 28–29 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_quadratic_variance_strip.ipynb`** | Carr–Madan quadratic payoff; discrete OTM strip ≈ Var(F_T) | Part I spanning / terminal var | eapi + trades |
| **`02_delta_hedge_gamma_pnl.ipynb`** | Γ-weighted (σ_h²−σ_t²) P&L identity | Part II | trades→1m + eapi ATM |
| **`03_log_contract_corridor_rv.ipynb`** | Log / corridor realised variance vs full-path RV | Part III | Vision **trades** |
| `04_local_var_calendar_straddle.ipynb` **done** | Dupire local-var / calendar straddle proxy | Part IV | eapi term structure |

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

- Parts I–IV (strip / δ-hedge Γ PnL / log-corridor / local var) covered — solid for slides/note.
