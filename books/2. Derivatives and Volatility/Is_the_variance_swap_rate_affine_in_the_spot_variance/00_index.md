# Is the variance swap rate affine in the spot variance? — Mancino, Scotti & Toscano (2020)

**PDF:** `Is the variance swap rate affine in the spot variance.pdf` (24 pages; text layer OK).  
**Source:** arXiv:2004.04015 / *Applied Mathematical Finance* — S&P500 2006–2018 evidence.

Empirics use **Binance USDM BTCUSDT** + **eapi** marks as crypto proxies for VIX² / Fourier spot-variance tests (no CBOE / OptionMetrics panel).

> Note: a richer single-notebook sketch also lives under `papers/rough-volatility/`; this book folder splits Focus+Extract themes for the books pipeline.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Exp-affine SV ⇒ \(VS=\Psi(\tau)V+\Phi(\tau)\) with \(\Psi,\Phi>0\) | §2.1, Prop 2.2–2.3 | Heston closed-form check |
| **EMRV** (affine drift + zero-mean \(Z\), possibly rough) still affine | §2.2, Prop 2.4 | Simulate EMRV vs 3/2 counterexample |
| 2-polynomial + jumps / discrete RV → quadratic corrections | §2.3, Prop 2.5–2.6 | Orthogonal quadratic OLS |
| Fourier spot variance + OLS of VIX² on \(\widehat V\) | §3 | Fejér / window RV + ATM² / forward RV |
| Crisis years → EMRV (insignificant intercept); jump years → quadratic | §3.2 | High- vs low-vol BTC regimes |

---

## Section map

| § | Title |
|---|---|
| 1 | Introduction |
| 2 | Variance swap rate and model set-up |
| 2.1 | Exponentially affine model |
| 2.2 | Exponentially mean-reverting variance (EMRV) |
| 2.3 | Polynomial model |
| 3 | Empirical study (S&P500) |
| 3.1 | Spot variance estimation (Fourier) |
| 3.2 | Affine / quadratic / polynomial OLS tests |
| 4 | Conclusions |
| App A | Proofs |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_affine_heston_vs_link.ipynb`** | Heston affine VS formula; 3/2 fails | §2.1 | eapi ATM params + synthetic paths |
| **`02_fourier_spot_var_ols.ipynb`** | Spot-\(V\) proxy + affine OLS vs forward-RV / ATM² | §3.1–3.2.1 | 1m + Vision trades + eapi |
| **`03_emrv_quadratic_regimes.ipynb`** | EMRV sim + orthogonal quadratic; vol regimes | §2.2–2.3, §3.2 | 1m + trades |
| `04_model_free_vs_strip.ipynb` **done** | Discrete OTM strip as VS vs ATM² | Prop 2.1 | eapi |
| `05_rough_bergomi_affine.ipynb` **done** | Rough-Bergomi as EMRV motif | §2.2 | synthetic |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto); paper uses equity calendars — note translation
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Paper themes (affine Heston, EMRV, strip, rough) covered by 01–05 — solid.
