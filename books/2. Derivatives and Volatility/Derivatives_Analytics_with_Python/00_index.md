# Derivatives Analytics with Python — Yves Hilpisch (Wiley, 2015)

**PDF:** `Derivatives Analytics with Python Data Analysis, Models, Simulation, Calibration and Hedging.pdf` (377 pages; text layer OK).  
**pypdf status:** chapter bookmarks present; TOC recovered from Contents (pp. v–x).

Empirics use **Binance USDM BTCUSDT** + **eapi** option marks as crypto proxies for the book’s equity-index / EURO STOXX–style examples (stylized facts, Fourier pricing, dynamic hedging).

---

## Claims map (book → research questions)

| Claim / theme | Where in book | Empirical angle (BTCUSDT) |
|---|---|---|
| Market-based valuation as process | Ch 2 | Marks vs model; hedgeable risks |
| **Market stylized facts** — fat tails, vol clustering, IV surface | **Ch 3** | 1m returns / RV cones vs eapi smile |
| Risk-neutral / complete markets (BSM, CRR) | Ch 4–5 | BS Greeks on eapi ATM |
| **Fourier-based option pricing** (Lewis / Carr–Madan) | **Ch 6** | Numerical CF price vs closed-form BSM |
| American options via LSM simulation | Ch 7 | Skip for smoke; planned later |
| General SVJ / BCC97 framework | Ch 9–10 | Toy Heston CF on BTC |
| **Model calibration** to option quotes / IVs | **Ch 11** | Calibrate BSM/Heston slice to eapi |
| **Dynamic hedging** P&L under BSM vs richer models | **Ch 13** | Discrete Δ-hedge on 1m path |

---

## Chapter map (TOC)

### Front matter
| Ch | Title | book p. |
|---|---|---|
| 1 | A Quick Tour | 1 |

### Part I — The Market
| Ch | Title | book p. |
|---|---|---|
| 2 | What is Market-Based Valuation? | 9 |
| 3 | **Market Stylized Facts** | 19 |

### Part II — Theoretical Valuation
| Ch | Title | book p. |
|---|---|---|
| 4 | Risk-Neutral Valuation | 49 |
| 5 | Complete Market Models | 71 |
| 6 | **Fourier-Based Option Pricing** | 95 |
| 7 | Valuation of American Options by Simulation | 127 |

### Part III — Market-Based Valuation
| Ch | Title | book p. |
|---|---|---|
| 8 | A First Example of Market-Based Valuation | 147 |
| 9 | General Model Framework | 169 |
| 10 | Monte Carlo Simulation | 187 |
| 11 | **Model Calibration** | 223 |
| 12 | Simulation and Valuation in the General Model Framework | 263 |
| 13 | **Dynamic Hedging** | 279 |
| 14 | Executive Summary | 303 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary chapters | Data |
|---|---|---|---|
| **`01_market_stylized_facts.ipynb`** | Returns, RV, IV surface vs normality benchmark | Ch 3 | 1m + eapi + Vision trades |
| **`02_fourier_option_pricing.ipynb`** | Lewis / FFT-style CF price vs BSM closed form | Ch 6 | eapi ATM params |
| **`03_dynamic_hedging.ipynb`** | Discrete Δ-hedge P&L under BSM vol | Ch 13 | 1m + eapi IV |
| `04_model_calibration_heston.ipynb` **done** | Calibrate SV slice to eapi | Ch 11 | eapi |
| `05_american_lsm.ipynb` **done** | LSM American put sketch | Ch 7 | 1m |
| `06_mcs_general_framework.ipynb` **done** | MCS European under toy SV | Ch 10 | synthetic + eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto); book uses equity calendars — note translation
- Do not modify sibling book folders (Natenberg, Taleb, Sinclair, Hilpisch Listed Vol, Vilkov, Trading Regime)

## Audit notes (2026-07-28)

- Market / Fourier / hedge / Heston calib / LSM / MCS covered — solid vs TOC Parts I–III.
