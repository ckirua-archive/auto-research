# Dynamic Hedging — Nassim Nicholas Taleb (Wiley, 1997)

**PDF:** `Dynamic_Hedging-Taleb.pdf` (516 scanned pages; ABBYY FineReader).  
**pypdf status:** no bookmarks / no extractable text layer — TOC recovered by reading Contents page images (pp. xi–xiv) and cross-checked against published TOC.

Empirics use **Binance USDM BTCUSDT** as a 24/7 liquid proxy via `papers/_utils` (prefer Vision `trades`; klines / eapi as needed). Taleb’s examples are OTC FX / equity / futures pits — every notebook documents the crypto translation.

---

## Claims map (book → research questions)

| Claim / theme | Where in book | Empirical angle (BTCUSDT) |
|---|---|---|
| Dynamic hedging is path-dependent; discrete rehedges leave residual risk | Intro; Ch 7–8 | Simulate BS delta hedges on 1m / trade clocks; P&L vs continuous ideal |
| **Liquidity holes**: depth vanishes; stops cascade; “reverse slippage” | **Ch 4** (p.68) | Trade-tape gaps, burst intensity, one-sided flow; stop-cascade proxies |
| Barrier / exotic hedges create **liquidity vacuums** near trigger | Ch 4; Ch 19–20 | Jump intensity near levels; barrier-knock P&L under thin tape |
| Delta is not always the hedge ratio; shadow risks | Ch 7 | Cash vs forward delta; discrete Δ mismatch vs local slope |
| **Gamma / shadow gamma**; θ–Γ rent | Ch 8 | Hedging P&L attribution: Γ·(ΔS)² vs θ bleed |
| **Vega / smile / surface**; sticky regimes | Ch 9 | eapi mark IV vs strike / T; RR / butterfly proxies |
| Distribution is not lognormal; fat tails, wrinkles | Ch 13–15 | Realized return kurtosis; RV cones vs IV |
| **Optionality of the dynamic hedge** (hard vs soft optionality; when *not* to hedge) | Ch 1 (hard/soft); Intro principles; Ch 16 | Compare always-hedge vs threshold / optional rehedge rules |
| Exotic binaries / barriers / multiasset | Part III Ch 17–23 | Static vs dynamic exotic hedges; barrier proximity stress |
| Correlation / Parkinson / variance ratios | Ch 6 | Parkinson vs close-to-close RV; variance-ratio stability |

---

## Chapter map (TOC)

### Introduction — Dynamic Hedging (p.1)
Principles of real-world dynamic hedging; general risk management.

### Part I — Markets, Instruments, People
| Ch | Title | p. |
|---|---|---|
| 1 | Introduction to the Instruments | 9 |
| 2 | The Generalized Option | 38 |
| 3 | Market Making and Market Using | 48 |
| 4 | **Liquidity and Liquidity Holes** | 68 |
| 5 | Arbitrage and the Arbitrageurs | 80 |
| 6 | Volatility and Correlation | 88 |

### Part II — Measuring Option Risks
| Ch | Title | p. |
|---|---|---|
| 7 | Adapting Black–Scholes–Merton: The Delta | 115 |
| 8 | Gamma and Shadow Gamma | 132 |
| 9 | Vega and the Volatility Surface | 147 |
| 10 | Theta and Minor Greeks | 167 |
| 11 | The Greeks and Their Behavior | 191 |
| 12 | Fungibility, Convergence, and Stacking | 208 |
| 13 | Some Wrinkles of Option Markets | 222 |
| 14 | Bucketing and Topography | 229 |
| 15 | Beware the Distribution | 238 |
| 16 | Option Trading Concepts | 256 |

### Part III — Trading and Hedging Exotic Options
| Ch | Title | p. |
|---|---|---|
| 17–18 | Binary Options (European / American) | 273 / 295 |
| 19–20 | Barrier Options (I)/(II) | 312 / 347 |
| 21 | Compound, Choosers, Higher-Order | 376 |
| 22 | Multiasset Options | 383 |
| 23 | Lookback and Asian | 403 |

### Part IV — Modules (A–G)
Brownian tutorial, risk neutrality, numeraire, correlation triangles, VaR, rankings, option pricing.

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary chapters | Data |
|---|---|---|---|
| **`01_liquidity_holes.ipynb`** | Liquidity holes, stop cascades, reverse-slippage proxies | Ch 4 | Vision **`trades`** (short cache) |
| **`02_dynamic_hedging_pnl.ipynb`** | Discrete Δ-hedge P&L; Γ–θ attribution; **optionality of the dynamic hedge** | Intro, Ch 7–8, Ch 1/16 | 1m klines (+ trades clock optional) |
| **`03_smile_vega_surface.ipynb`** | Smile / surface; sticky strike vs sticky delta sketch | Ch 9 | eapi marks + 1m RV |
| `04_barrier_liquidity_vacuum.ipynb` **done** | Barrier hedges as liquidity vacuum | Ch 4, 19–20 | trades near levels + eapi |
| `05_shadow_gamma_distribution.ipynb` **done** | Shadow gamma; fat-tail wrinkles | Ch 8, 13–15 | 1m / trades |
| `06_exotic_binary_barrier_hedges.ipynb` *(deferred — covered by 04)* | Binary / barrier static vs dynamic | Ch 17–20 | eapi + path sim |
| `07_parkinson_variance_ratios.ipynb` **done** | Parkinson / VR vs close-close | Ch 6 | 1m / 1h klines |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto), not Taleb’s pit calendars
- Do not modify sibling book folders (Natenberg, Trading Regime Analysis)

## Audit notes (2026-07-27)

- Deferred (cap): `06_exotic_binary_barrier_hedges.ipynb` — covered thematically by 04 barrier vacuum + path sims.
- Remaining intentional deferrals: `06_exotic_binary_barrier_hedges.ipynb`

## Audit notes (2026-07-28)

- Reconfirmed: liquidity / dynamic hedge / smile / barrier vacuum / shadow gamma / Parkinson covered.
- Deferred exotic binary module (near-dup of 04); Part IV modules A–G remain light (cap).
