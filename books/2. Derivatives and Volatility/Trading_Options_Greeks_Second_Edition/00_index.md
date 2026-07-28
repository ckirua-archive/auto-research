# Trading Options Greeks — Dan Passarelli (2nd ed.)

**PDF:** `Trading Options Greeks How Time, Volatility, and Other Pricing Factors Drive Profits, Second Edition.pdf` (345 pp.; Wiley / Bloomberg Press, 2012).  
**pypdf status:** text layer OK; no PDF bookmarks — TOC from Contents (PDF p.6–9); book page ≈ PDF page − ~12 for Ch.1+.

Practitioner guide to **option greeks**, **IV vs HV**, skew, and **delta-neutral** / gamma-scalping structures. Equity examples → **BTCUSDT** crypto proxy; Vision **trades**; **eapi** for marks / smile.

---

## Claims map (book → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Greeks measure sensitivity; delta/gamma/theta/vega drive P&L | Ch 2 | BS greeks on eapi ATM vs spot moves |
| HV vs IV; skew encodes OTM demand | Ch 3 | Trade-based RV vs eapi ATM/skew |
| Short-vol strategies monetize premium / theta | Ch 5 | Short ATM straddle mark vs RV |
| Delta-neutral isolates IV view | Ch 12 | Discrete Δ-hedge long/short ATM |
| Gamma scalping / hedging trades realised vol | Ch 13 | Hedge-rehedge P&L vs delivered RV |
| Straddles/strangles as pure vol structures | Ch 15 | Short straddle/strangle smoke P&L |

---

## Chapter map (PDF page ≈ book page + ~12 for body)

| PDF p. | Chapter |
|---|---|
| 6–9 | Contents |
| ~18 | Ch 1 The Basics |
| ~35 | **Ch 2** Greek Philosophy |
| ~67 | **Ch 3** Understanding Volatility |
| ~85 | Ch 4 Option-Specific Risk |
| ~107 | **Ch 5** Vol-selling intro |
| ~125 | Ch 6 Put-Call Parity |
| ~175 | Ch 9 Vertical Spreads |
| ~197 | Ch 10 Wing Spreads |
| ~221 | Ch 11 Calendar / Diagonal |
| ~249 | **Ch 12** Δ-neutral: trading IV |
| ~265 | **Ch 13** Δ-neutral: trading RV / gamma scalp |
| ~281 | Ch 14 Volatility charts |
| ~297 | **Ch 15** Straddles and Strangles |
| ~319 | Ch 16 Ratio / complex spreads |
| ~337 | Ch 17 Putting Greeks into action |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_Greeks_Delta_Gamma_Vega.ipynb`** | BS greek surface; ATM delta/gamma/vega vs spot | Ch 2 | eapi + 1m |
| **`02_IV_vs_HV_Skew.ipynb`** | Historical vs implied; skew snapshot | Ch 3 | Vision **trades** + eapi |
| **`03_Delta_Neutral_Gamma_Scalp.ipynb`** | Δ-neutral / gamma-scalp P&L vs RV | Ch 12–13 | trades + eapi ATM |
| `04_Short_Straddle_Strangle.ipynb` **done** | Short vol structures | Ch 5 / 15 | eapi |
| `05_Calendar_Term_Structure.ipynb` **done** | Calendar / term IV | Ch 11 | eapi |
| **`06_Vertical_Wing_Spreads.ipynb`** | Verticals; butterfly / iron condor | Ch 9–10 | eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Equity examples are **proxies** — do not invent equity-panel claims
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Added `06_Vertical_Wing_Spreads.ipynb` for Ch 9–10 (was THIN vs TOC).
- Deferred: Ch 4 option-specific risk depth, Ch 6 parity (near-dup Hull/0246), Ch 14/16–17 action chapters (cap).
