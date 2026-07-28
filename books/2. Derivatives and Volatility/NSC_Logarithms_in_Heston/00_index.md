# Not-so-complex Logarithms in the Heston Model — Kahl & Jäckel (Wilmott)

**PDF:** `NSC Logarithms in Heston.pdf` (10 pages; Wilmott magazine technical article).  
**Authors:** Christian Kahl, Peter Jäckel (ABN AMRO / Univ. Wuppertal).  
**pypdf status:** scanned-ish magazine layout but text layer OK; page numbers 94–103.

Addresses **complex-log / complex-power branch cuts** that break naive Heston Fourier pricing for moderate–long maturities or strong mean reversion. Fix: continuous phase via **rotation count** on \(G(u)\), plus \([0,1]\) Gauss–Lobatto transform with analytic \(u\to0,\infty\) limits. Empirics: price BTCUSDT eapi ATM/wings with robust vs naive CF.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Principal-branch \(\ln\) / \(G^\alpha\) → **jumps in \(f_j(u)\)** | §2 Figs 1–4 | Plot naive \(f_1\) discontinuities |
| Root cause is **complex power** branch, not only \(\ln\) | §2 | \(\alpha\in\mathbb{Z}\) kills jumps |
| **Rotation-count** keeps \(\arg G\) continuous (eqs 21–33) | §2–3 | Implement continuous \(C,D\) |
| Asymptotics \(C_\infty\) + map \(u=-\ln x/C_\infty\) → stable GL quad | §3 Prop 3.1–3.3 | Price \(\tau\) up to decades |
| Works for extreme OTM / long \(\tau\) (Fig 7) | §3–4 | Compare naive vs robust vs eapi |

---

## Section map

| § | Title | Mag. p. |
|---|---|---|
| Abstract / Intro | Heston SDEs; call via Fourier (3)–(4) | 94 |
| 1 | Characteristic function \(C,D,c,d\) | 94–95 |
| 2 | Two types of complex discontinuity; \(G(u)\) spiral | 95–97 |
| 3 | Rotation count + integration transform + \(f_j(0)\) | 97–100 |
| 4 | Conclusion | 101 |
| App A | Proofs (Props 3.1–3.3) | 101–102 |
| Refs | Heston, Lee, Carr–Madan, … | 102–103 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_principal_branch_discontinuities.ipynb`** | Naive CF → \(f_1\) jumps vs continuous | §2 | synthetic Heston params |
| **`02_rotation_count_pricing.ipynb`** | Rotation-count \(C,D\); price vs BS | §2–3 | eapi ATM tenor/IV seed |
| **`03_long_maturity_vs_eapi.ipynb`** | Long-\(\tau\) robust smile vs eapi wings | §3–4 | eapi + short Vision trades |
| `04_gauss_lobatto_transform.ipynb` **done** | \(x\in[0,1]\) transform + boundary limits | §3 | synthetic |
| `05_alpha_integer_no_jump.ipynb` **done** | \(\alpha\in\mathbb{Z}\) case (Fig 2) | §2 | synthetic |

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

- Short note; branch cuts / rotation count / long-τ / quadrature / integer-α covered — solid.
