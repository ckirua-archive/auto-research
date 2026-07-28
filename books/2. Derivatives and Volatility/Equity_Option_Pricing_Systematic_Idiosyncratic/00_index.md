# Equity Option Pricing with Systematic and Idiosyncratic Volatility and Jump Risks — Zhe Li (JRFM, 2020)

**PDF:** `Equity_Option_Pricing_with_Systematic_and_Idiosyncratic_Volatility_and_Jump_Risks.pdf` (18 pages; text layer OK).  
**pypdf status:** journal article (no chapter bookmarks); TOC = §1–4 from body.

Paper prices **individual equity** options under a CAPM-style factor structure with four risk channels: systematic / idiosyncratic **diffusion** and systematic / idiosyncratic **jumps**, via Fourier inversion of affine CFs. Empirics in the paper: SPX + AAPL. Here we proxy with **BTCUSDT** (market factor) + **ETHUSDT** (individual equity) and Binance **eapi** marks.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (crypto) |
|---|---|---|
| Equity options have a strong **factor structure** | §1, abstract | BTC–ETH return β; common IV moves |
| Four risks: sys/idio diffusion + sys/idio jumps | §2.1 | Jump-day β vs quiet-day β |
| Closed-form index & equity prices via **Fourier inversion** | §2.2–2.3 | Lewis-style CF call vs BSM on eapi ATM |
| Diffusive β low, **jump β** higher (AAPL vs SPX) | §3 Table 1 | Estimate β_diff vs β_jump on BTC/ETH |
| Model beats 2-FSV / 2-SV / 2-SVJ OOS, esp. short DOTM | §3.3 | eapi wing errors under β_jump shocks |

---

## Section map

| § | Title | PDF p. (0-index ≈) |
|---|---|---|
| 1 | Introduction | 0–2 |
| 2 | Equity Option Valuation (model + CF + theorems) | 2–7 |
| 2.1 | Model Description (β_diff, β_jump) | 2–4 |
| 2.2 | Characteristic Functions | 4–6 |
| 2.3 | Valuation of European Index and Equity Options | 6–7 |
| 3 | Empirical Studies (SPX / AAPL calibration) | 8–16 |
| 4 | Conclusions | ~17 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_systematic_idiosyncratic_decomp.ipynb`** | β_diff / jump-day β; sys vs idio RV | §2.1, §3 | BTC+ETH 1m / Vision trades |
| **`02_fourier_factor_option_pricing.ipynb`** | Affine CF → Fourier call vs BSM | §2.2–2.3 | eapi ATM + toy params |
| **`03_jump_beta_smile_impact.ipynb`** | β_jump vs β_diff on smile / wings | §3 | eapi BTC (+ ETH if available) |
| `04_two_step_calibration_sketch.ipynb` **done** | Index then equity calibration | §3.2 | eapi |
| `05_oos_dotm_errors.ipynb` **done** | Short-tenor DOTM relative errors | §3.3 | eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto)
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Short paper §1–4; 01–05 cover decomp / Fourier / jump-β / calib / OOS — solid.
