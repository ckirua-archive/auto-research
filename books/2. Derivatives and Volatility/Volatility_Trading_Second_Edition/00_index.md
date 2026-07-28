# Volatility Trading — Euan Sinclair (2nd ed.)

**PDF:** `Volatility Trading, Second Edition.pdf` (~298 pages; Wiley Trading, 2013).  
**pypdf status:** text layer OK; no PDF bookmarks — TOC from Contents (PDF p.6–9); book page ≈ PDF page − ~15 for Ch.1+.

Practitioner book on **measuring / forecasting vol**, **IV dynamics**, **hedging**, **variance premium**, and VIX/ETF products. Empirics: **BTCUSDT**; Vision **trades**; Binance **eapi**; short caches.

---

## Claims map (book → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Close-to-close vol is noisy; Parkinson/GK / HF improve estimators | Ch 2 | Trade RV vs Parkinson/GK on 1m |
| Vol is not constant; fat tails, vol-of-vol | Ch 3 | Rolling HV + return kurtosis |
| Variance premium: IV tends to exceed subsequent RV | Ch 4 / 11 | ATM IV − delivered RV |
| Discrete Δ-hedge P&L is path-dependent | Ch 6–7 | Hedge-rehedge ATM vs RV |
| Smile / term structure dynamics matter for edge | Ch 5 | eapi skew + term snapshot |
| VIX / vol products are equity-centric | Ch 12 | note only — crypto proxy via eapi IV |

---

## Chapter map (PDF page ≈ book page + ~15)

| PDF p. | Chapter |
|---|---|
| 6–9 | Contents |
| ~20 | **Ch 1** Option Pricing (BSM) |
| ~34 | **Ch 2** Volatility Measurement |
| ~56 | **Ch 3** Stylized Facts |
| ~70 | **Ch 4** Volatility Forecasting / variance premium |
| ~88 | **Ch 5** Implied Volatility Dynamics |
| ~114 | **Ch 6** Hedging |
| ~138 | **Ch 7** Distribution of Hedged Option Positions |
| ~152 | Ch 8 Money Management |
| ~184 | Ch 9 Trade Evaluation |
| ~208 | Ch 10 Psychology |
| ~234 | **Ch 11** Generating Returns through Volatility |
| ~244 | Ch 12 The VIX |
| ~252 | Ch 13 Leveraged ETFs |
| ~260 | Ch 14 Life Cycle of a Trade |
| ~270 | Ch 15 Conclusion |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_vol_estimators_hf.ipynb`** | Close-to-close vs Parkinson/GK vs trade HF RV | Ch 2 | Vision **trades** + 1m |
| **`02_variance_premium_iv_hv.ipynb`** | IV − realised; variance premium smoke | Ch 4 / 11 | trades + eapi |
| **`03_delta_hedge_path_pnl.ipynb`** | Discrete Δ-hedge path P&L vs RV | Ch 6–7 | trades + eapi ATM |
| `04_smile_term_dynamics.ipynb` **done** | Smile / term structure | Ch 5 | eapi |
| `05_stylized_facts_vol.ipynb` **done** | Clustering / fat tails | Ch 3 | trades |
| **`06_vix_proxy_crypto.ipynb`** | MFIV / VIX-style index; spot–vol co-move | Ch 12 | eapi + 1m |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Equity / VIX examples are **proxies** — do not invent equity-panel claims
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Added `06_vix_proxy_crypto.ipynb` for Ch 12 VIX theme.
- Deferred: Ch 8–10 money mgmt / psychology / trade eval (ops); Ch 13 leveraged ETFs (equity product, not crypto-native).
