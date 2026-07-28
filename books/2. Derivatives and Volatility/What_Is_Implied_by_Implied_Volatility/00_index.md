# What Is Implied by Implied Volatility? — Elie Ayache (Wilmott)

**PDF:** `what-is-implied-by-implied-volatility.pdf` (8 pages; Wilmott magazine).  
**pypdf status:** text layer OK; article starts mid-flow (scan/clip of column); no bookmarks.

Philosophical / market-ontology essay: implying IV from option prices **already
presupposes hedging**; taking the market seriously forces **stochastic IV /
vol-of-vol** and endless **recalibration**. Critiques “false recalibration”
exercises (incl. Ahmad–Wilmott constant-vol fantasies).

Empirics (operational proxies only): **BTCUSDT**; Vision **trades**; **eapi** marks;
short caches. We do **not** claim to settle Ayache’s metaphysics — only to smoke
the measurable shadows (IV≠hedge vol P&L; IV path vol; update-vs-fixed hedge).

---

## Claims map (article → research questions)

| Claim / theme | Where (PDF p.) | Empirical angle (BTCUSDT) |
|---|---|---|
| IV presupposes a hedge; which vol was used to hedge? | p.1–2 | Price @ IV, hedge @ alternate σ |
| Implying IV makes vol stochastic — “IV implies vol-of-vol” | p.4–5 | ATM IV time-series vol (eapi snapshots / path proxy) |
| Market forces recalibration; hedging through model risk | p.6–8 | Fixed-IV vs updating-IV Δ-hedge P&L |
| Local-vol as sole state is the wrong reduction | p.8 | Skew snapshot note (eapi) |

---

## Section map

| Block | Title | PDF p. |
|---|---|---|
| Opening | Hedging presupposition of IV | 1–2 |
| Word → concept | IV as market / forecast of future | 2–5 |
| False recalibration | Ahmad–Wilmott / SV path P&L critique | 6–7 |
| Reality | Open recalibration / regime-switching sketch | 8 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_iv_vs_hedge_vol_pnl.ipynb`** | Price with IV, hedge with different σ | Opening / Ahmad–Wilmott shadow | trades + eapi |
| **`02_stochastic_iv_vol_of_vol.ipynb`** | IV path volatility / vol-of-vol proxy | “implied by implied” | eapi + 1m RV |
| **`03_recalibration_vs_fixed_hedge.ipynb`** | Fixed vs updating hedge vol along path | False recalibration | trades + eapi |
| `04_skew_needs_extra_hedges.ipynb` **done** | More instruments than local-vol | Reality | eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**)
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Short essay; IV vs hedge vol / vol-of-vol / recalibration / skew hedges covered — solid.
