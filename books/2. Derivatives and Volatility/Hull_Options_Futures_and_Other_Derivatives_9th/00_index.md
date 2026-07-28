# Options, Futures, and Other Derivatives — John C. Hull (9th ed.)

**PDF:** `Hull J.C.-Options, Futures and Other Derivatives_9th edition.pdf` (~891 pp.; Pearson, 2015).  
**pypdf status:** chapter bookmarks OK; front-matter scanned lightly.

Hull is encyclopedic — this folder ships a **focused smoke set of 3 notebooks** on core OFOD themes (not a chapter-by-chapter rewrite). Empirics use **Binance USDM BTCUSDT** + **eapi** via `papers/_utils` (prefer Vision **`trades`** when tape matters).

---

## Claims map (book → research questions)

| Claim / theme | Where in book | Empirical angle (BTCUSDT) |
|---|---|---|
| Forward/futures vs spot; investment vs consumption assets; basis / hedge ratio | **Ch 2–3, 5** | Spot vs “synthetic forward”; OLS hedge; carry sketch |
| BSM prices European options; Greeks manage risk dimensions | **Ch 15, 19** | BS vs eapi mark; Δ/Γ/Θ/Vega on ATM |
| Traders use BSM with **strike/tenor-dependent IV** (smile / surface); swaps exchange cash flows | **Ch 20**; **Ch 7** (+ vol-swap intuition) | eapi smile / RR; fixed-vs-floating RV “swap” sketch |

---

## Chapter map (full TOC — bookmarks)

| Ch | Title | file p. |
|---|---|---|
| 1 | Introduction | 23 |
| 2 | Mechanics of futures markets | 46 |
| 3 | Hedging strategies using futures | 71 |
| 4 | Interest rates | 99 |
| 5 | **Determination of forward and futures prices** | 126 |
| 6 | Interest rate futures | 154 |
| 7 | **Swaps** | 174 |
| 8–9 | Securitization / OIS & funding | 207 / 222 |
| 10–12 | Options markets / properties / strategies | 235+ |
| 13–14 | Binomial trees; Wiener / Itô | 296 / 324 |
| 15 | **The Black–Scholes–Merton model** | 343 |
| 16–18 | ESOs; index/FX; futures options | 376+ |
| 19 | **The Greek letters** | 421 |
| 20 | **Volatility smiles** | 453 |
| 21–36 | Numerics, VaR, credit, exotics, IR models, energy, mishaps… | 472+ |

---

## Focus+Extract notebooks (smoke set)

| Notebook | Theme | Primary chapters | Data |
|---|---|---|---|
| **`01_Forwards_Futures_Basis_Hedge.ipynb`** | Forward pricing intuition, basis, minimum-variance hedge | Ch 2–3, 5 | Vision **`trades`** / 1m |
| **`02_BSM_Greeks_Risk.ipynb`** | BSM price + Greek risk management | Ch 15, 19 | eapi + 1m |
| **`03_Vol_Smile_and_Swaps.ipynb`** | IV smile / surface; swap cash-flow & RV swap sketch | Ch 20, 7 | eapi + 1m |

| **`04_Binomial_Tree_European.ipynb`** | CRR binomial → BSM convergence | Ch 13 | eapi ATM |
| **`05_Option_Strategies_Parity.ipynb`** | Put–call parity; spreads / combos | Ch 11–12 | eapi + BS payoff |

**Still deferred (intentional OFOD limit):** IR trees / HJM (Ch 31–32), credit (Ch 24–25), exotics (Ch 26), VaR (Ch 22), energy (Ch 34), mishaps (Ch 36 — overlaps HOFM), GARCH vol (Ch 23 — overlaps Sinclair), ESO/FX/futures-options depth (Ch 16–18).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto); Hull equity examples often use 252 — note translation
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Added `05_Option_Strategies_Parity.ipynb` for core listed-options Ch 11–12 (parity + strategies).
- Still deferred (intentional OFOD limit): IR/HJM, credit, energy, VaR, exotics; Ch 16–18 / 23 depth covered elsewhere or non-crypto-native.
