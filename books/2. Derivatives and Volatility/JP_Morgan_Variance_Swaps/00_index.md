# Variance Swaps — J.P. Morgan European Equity Derivatives Research

**PDF:** `[JP Morgan] Variance Swaps.pdf` (104 pp.; London, **17 November 2006**).  
**Authors:** Peter Allen, Stephen Einchcomb, Nicolas Granger (Investment Strategies No. 28).  
**pypdf status:** text layer OK; bookmarks broken (DOI-style outline) — TOC recovered from Contents pp. 2 / body.

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; cached **1m** / **eapi** Europeans as crypto proxies for Euro Stoxx variance / options surfaces).

---

## Claims map (note → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Variance swaps = direct RV exposure; **convex in vol** → trade above ATM | Intro; §1.4 | Payoff \(N_{\mathrm{var}}(RV-K^2)\); compare ATM² vs eapi MFIV |
| Vega vs variance notional; accruing RV; forward variance additivity | §1.3–1.7 | Discrete RV accrual; forward-var slice from rolling windows |
| Var strike ≈ ATM + skew/convexity premium; **vol risk premium** | §2.3–2.6 | eapi ATM IV vs MFIV strip; IV² − RV sign |
| Rolling **short variance** harvests equity VRP | §3.3 | Short VSW excess \(RV/K_{\mathrm{var}}-1\) on smoke path |
| Replication = static OTM strip + delta hedge (path-indep. dollar gamma) | §4.4–4.5 | Discrete eapi OTM put+call strip → synthetic \(K_{\mathrm{var}}\) |

---

## TOC (PDF page ≈ note page)

| Part | Sections | PDF p. |
|---|---|---|
| **1 Mechanics** | 1.1 RV … 1.9 term sheet | 8–23 |
| **2 Market** | 2.1 development … 2.9 term structure | 24–43 |
| **3 Uses** | 3.1 view … 3.11 equity vs credit | 44–71 |
| **4 Replication** | 4.1 delta/gamma … 4.11 why not vol swaps | 72–93 |
| **5 Future** | VIX futures, conditional var, other assets | 94–97 |
| References | — | 98+ |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_RV_Mechanics_Convexity_Notional.ipynb`** | Discrete RV; var-swap P&L; convexity vs linear vol | §1.1–1.5 | Vision **`trades`** → 1m/1h |
| **`02_VRP_ATM_vs_Var_Strike.ipynb`** | ATM² vs fair var; VRP / rolling short variance | §2.3–2.6, §3.3 | trades + eapi |
| **`03_Replication_OTM_Strip.ipynb`** | Model-free OTM strip → synthetic \(K_{\mathrm{var}}\) | §4.4–4.5 | eapi marks |
| `04_Forward_Variance_Term_Structure.ipynb` **done** | Forward var from additivity; term-structure slope | §1.7, §2.9, §3.9 | longer 1m |
| `05_Skew_Convexity_vs_Vanilla.ipynb` **done** | Var vs delta-hedged vanilla (skew/convexity) | §3.10, §4.6 | eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke). (`smoke` OK).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; fall back / extend with cached `data/BTCUSDT_*`; on miss download **≤1–3 days**
- Annualize with **365** (crypto); note equity 252-day convention in PDF
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Primer sections on RV / VRP / replication / forward var / skew convexity covered — solid.
