# The Pricing of Spread Option Using Simulation — Erfanian, Ghaznavi & Shakibaei (2017)

**PDF:** `The_pricing_of_spread_option_using_simulation.pdf` (5 pages; IJAMR 6(4) 121–124; ResearchGate export with cover).  
**pypdf status:** text layer OK; short article (no chapter bookmarks) — TOC from §1–6 body.

Paper prices the two-asset **spread** payoff \(\max(S_1-S_2-K,0)\) under correlated GBM via **Monte Carlo** and **Multilevel Monte Carlo (MLMC)** with **Milstein** discretisation (Giles). Empirics: **BTCUSDT + ETHUSDT**; Vision **trades** for realised \(\rho,\sigma\); **eapi** ATM vols as BS/MC inputs; short caches.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (crypto) |
|---|---|---|
| Spread payoff \(\max(S_1-S_2-K,0)\) under dual GBM with corr \(\rho\) | §3 eq (1)–(4) | BTC–ETH spread K from cash/forward units |
| Standard MC cost \(O(\varepsilon^{-3})\); slow \(\sqrt{n}\) variance | §1, §4 | Smoke MC vs closed-form Kirk/Margrabe-ish |
| MLMC telescoping + Milstein → cost \(O(\varepsilon^{-2})\) (\(\beta=2\)) | §4–4.1 | Level variances \(V_\ell\) slope ~2 |
| Numerical: MLMC ~4–9× cheaper than MC at fixed \(\varepsilon\) | §5 Table 1 | Cost ratio proxy on BTC/ETH params |
| Optimal path counts \(N_\ell\) grow on coarse levels | §5 Table 2 | Smoke \(N_\ell\) schedule |

---

## Section map

| § | Title | PDF p. (0-index ≈) |
|---|---|---|
| cover | ResearchGate cover | 0 |
| 1 | Introduction | 1 |
| 2 | Theoretical backgrounds / research history | 1–2 |
| 3 | Definitions (spread payoff, dual SDE) | 2 |
| 4 | Multilevel Monte Carlo + complexity thm + algorithm | 2–3 |
| 5 | Simulation results (Tables 1–2, Fig 1) | 3–4 |
| 6 | Conclusion | 4 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_spread_mc_btc_eth.ipynb`** | GBM MC price of \(\max(S_1-S_2-K,0)\) vs Kirk approx | §3, §5 | Vision trades + 1m BTC/ETH |
| **`02_milstein_vs_euler_paths.ipynb`** | Euler vs Milstein path bias on spread | §4–5 | realised σ, ρ |
| **`03_mlmc_vs_mc_cost.ipynb`** | Multilevel vs MC variance/cost smoke | §4–5 | trades + eapi |
| `04_kirk_vs_mc_grid.ipynb` **done** | Strike/ρ grid Kirk vs MC | §3 | eapi |
| `05_control_variate_margrabe.ipynb` **done** | Margrabe (K=0) CV for K>0 | §3 | longer window |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; fall back / extend with cached `data/BTCUSDT_*` / `ETHUSDT_*`; on miss download **≤1–3 days**
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- MC / Milstein / MLMC / Kirk / control-variate covered — solid for article.
