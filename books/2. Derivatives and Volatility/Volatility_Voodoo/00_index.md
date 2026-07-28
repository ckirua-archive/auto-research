# Volatility Voodoo — Kent Osband (Wilmott)

**PDF:** `Volatility Voodoo.pdf` (4 pages; Wilmott magazine column *Finformatics*).  
**pypdf status:** text layer OK; no TOC/bookmarks (short article).

Argument: **rational Bayesian learning** about regime (High/Low dividend drift)
generates **excess price volatility**, fat short-horizon tails, long-horizon
**mean reversion / bimodality**, and GARCH/EGARCH-like vol clustering — without
“irrational” behavioral fluff.

Empirics: **BTCUSDT** as market proxy; Vision **trades**; short caches. Simulation
mirrors Osband’s toy parameters where useful.

---

## Claims map (article → research questions)

| Claim / theme | Where (PDF p.) | Empirical angle (BTCUSDT) |
|---|---|---|
| Learning + regime uncertainty → price vol ≫ dividend/fundamental vol | p.1–2 | Toy MC: price vol vs D vol |
| Short-horizon fat tails; kurtosis decays slower than i.i.d. | p.2–3 | Trade/1m return kurtosis by horizon |
| Multi-year returns can be bimodal / platykurtic (mean reversion) | p.3–4 | Longer BTC return histograms (1m cache) |
| Rolling vol spurts + serial corr look like GARCH/EGARCH | p.4 | EGARCH(1,1)-ish fit on BTC log-vol |

---

## Section map

| Block | Title | PDF p. |
|---|---|---|
| Intro | Excess vol from learning / P/D updating | 1 |
| Simulation | Regime params; belief process; MC setup | 2 |
| Excess vol & tails | 1d vol ~3× dividend; kurtosis | 2–3 |
| Horizons | Kurtosis decay; 5y twin peaks | 3–4 |
| Time patterns | Rolling vol; EGARCH fit story | 4 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_regime_learning_excess_vol.ipynb`** | Toy regime-learning MC; excess price vol | Simulation | synthetic (+ BTC HV ref) |
| **`02_horizon_kurtosis_mean_reversion.ipynb`** | Kurtosis vs horizon; return histograms | Excess vol & horizons | Vision **trades** + 1m |
| **`03_egarch_rolling_vol_patterns.ipynb`** | Rolling vol clustering; EGARCH-style regression | Time patterns | trades / 1m |
| `04_belief_multiplier_vol_of_vol.ipynb` **done** | p(1−p) belief multiplier | Learning eqn | synthetic |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**)
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Short article; regime-learning / kurtosis / EGARCH / belief multiplier covered — solid.
