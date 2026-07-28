# Implementing Derivatives Models — Les Clewlow & Chris Strickland (Wiley, 1998)

**PDF:** `Implementing Derivatives Models.pdf` (331 pages; **scanned / no text layer** — TOC recovered from published Wiley contents).  
**pypdf status:** image-only pages; chapter map from Clewlow–Strickland published TOC.

Empirics use **Binance USDM BTCUSDT** + **eapi** option marks as crypto proxies for the book’s equity / FX-style numerical examples (trees, MC, FD Greeks).

---

## Claims map (book → research questions)

| Claim / theme | Where in book | Empirical angle (BTCUSDT) |
|---|---|---|
| BSM PDE / closed form as benchmark | **Ch 1** | eapi ATM vs BS price |
| **Binomial method** (CRR / general) converges to BS | **Ch 2** | Tree price vs BS at eapi (K,T,σ) |
| Hedge sensitivities from trees | Ch 2.5 | Δ/Γ from bumping tree vs BS Greeks |
| **Trinomial / finite-difference** PDE solvers | **Ch 3** | Explicit / CN sketch vs BS |
| **Monte Carlo** for Europeans / path-dependents | **Ch 4** | GBM MC vs BS; antithetic |
| Implied trees / exotics | Ch 5 | Skip for smoke; planned later |
| Short-rate trees / HJM | Ch 6–10 | Skip (rates); not crypto-native |

---

## Chapter map (TOC)

### Part I — Implementing models in a generalised Black–Scholes world

| Ch | Title | book p. (approx) |
|---|---|---|
| 1 | The Black–Scholes World, Option Pricing and Numerical Techniques | 3 |
| 2 | **The Binomial Method** | 10 |
| 3 | **Trinomial Trees and Finite Difference Methods** | 52 |
| 4 | **Monte Carlo Simulation** | 82 |
| 5 | Implied Trees and Exotic Options | 134 |

### Part II — Interest-rate derivatives

| Ch | Title | book p. (approx) |
|---|---|---|
| 6 | Option Pricing / Hedging / IR numerical techniques | 181 |
| 7 | Term Structure Consistent Models | 208 |
| 8 | Constructing Binomial Trees for the Short Rate | — |
| 9 | Constructing Trinomial Trees for the Short Rate | — |
| 10 | The Heath–Jarrow–Morton Model | 290 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary chapters | Data |
|---|---|---|---|
| **`01_binomial_bsm_convergence.ipynb`** | CRR binomial → BS; Δ from tree | Ch 2 | eapi ATM + 1m + Vision trades |
| **`02_monte_carlo_european.ipynb`** | GBM MC vs BS; antithetic variance | Ch 4 | eapi ATM + trades intensity |
| **`03_trinomial_fd_greeks.ipynb`** | Trinomial / explicit FD price & Greeks | Ch 3 | eapi ATM + 1m RV |
| `04_implied_trees_smile.ipynb` **done** | Derman–Kani / local-vol sketch | Ch 5 | eapi smile |
| `05_barrier_mc.ipynb` **done** | Path-dependent MC | Ch 2.10 / 4 | 1m |
| `06_discrete_dividend_binomial.ipynb` *(deferred — not crypto-native)* | Cash / proportional dividend trees | Ch 2.7–2.8 | synthetic |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto)
- Do not modify sibling book folders
- **Issue:** PDF is scanned — quotes/extracts are paraphrased from published TOC + standard Clewlow–Strickland content, not OCR’d page text

## Audit notes (2026-07-27)

- Deferred (rates/dividends): `06_discrete_dividend_binomial.ipynb` — equity dividend trees not crypto-native.
- Remaining intentional deferrals: `06_discrete_dividend_binomial.ipynb`

## Audit notes (2026-07-28)

- Part I numerics (binomial / trinomial-FD / MC / implied trees / barriers) covered.
- Deferred Part II short-rate / HJM (Ch 6–10) and discrete-dividend trees — not crypto-native.
