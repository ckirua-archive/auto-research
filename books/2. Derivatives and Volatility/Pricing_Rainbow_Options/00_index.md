# Pricing Rainbow Options — Ouwehand & West (Wilmott)

**PDF:** `Pricing Rainbow Options.pdf` (7 pages; Wilmott technical article).  
**pypdf status:** text layer OK; short article (no chapter bookmarks) — TOC from §1–10 body.

Paper derives **Black–Scholes** prices for multi-asset **rainbow** options (exchange / Margrabe, call-on-max/min, best-of assets or cash) via **change-of-numéraire**, with bivariate/trivariate normals. Empirics here: **BTCUSDT + ETHUSDT** as the two colours; Vision **trades** for realised ρ/σ; **eapi** ATM vols as BS inputs; short caches.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (crypto) |
|---|---|---|
| Rainbow = payoff on ≥2 underlyings (colours) | §1 | BTC+ETH joint paths |
| Margrabe exchange = BS on \(S_1/S_2\) with \(\sigma^2=\sigma_1^2+\sigma_2^2-2\rho\sigma_1\sigma_2\) | §3–4 | Closed form vs MC on BTC/ETH |
| Change of numéraire → EMM for asset ratios | §4 | Verify \(\sigma_{\mathrm{rel}}\) from realised cov |
| Stulz two-asset max/min + min–max parity | §5 | Call-on-max vs vanillas − call-on-min |
| n-asset via multivariate normals / MC check | §6 | MC call-on-max (2 assets + cash) |
| Deltas / hedging under BS rainbow | §8 | Finite-diff Δ vs portfolio P&L |

---

## Section map

| § | Title | PDF p. (0-index ≈) |
|---|---|---|
| 1 | Definition of a Rainbow Option | 0 |
| 2 | Notation and Setting | 0–1 |
| 3 | The Result of Margrabe | 1 |
| 4 | Change of Numeraire | 1–2 |
| 5 | The Results of Stulz | 2 |
| 6 | Many Asset Rainbow Options | 2–4 |
| 7 | Finding the Value of Puts | 4–5 |
| 8 | Deltas of Rainbow Options | 5 |
| 9 | Capital Guarantee | 5–6 |
| 10 | Pricing Rainbow Options in Reality | 6 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_margrabe_exchange_btc_eth.ipynb`** | Margrabe exchange price; σ_rel from ρ | §3–4 | Vision trades + 1m BTC/ETH |
| **`02_stulz_call_on_max_min.ipynb`** | Call-on-max / min + parity | §5–6 | eapi ATM + realised ρ |
| **`03_rainbow_mc_vs_closed_form.ipynb`** | MC vs closed form; Δ hedge sketch | §6, §8, §10 | trades + eapi |
| `04_best_of_assets_or_cash.ipynb` **done** | max(S1,S2,K) formula | §6.2 | eapi |
| `05_trivariate_three_asset.ipynb` *(deferred — cap / need 3rd underlier)* | n=3 rainbow + cash | §6 | BTC/ETH + proxy |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; fall back / extend with cached `data/BTCUSDT_*` / `ETHUSDT_*`; on miss download **≤1–3 days**
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-27)

- Deferred (cap): `05_trivariate_three_asset.ipynb` — need third liquid underlier; BTC/ETH covered in 01–04.
- Remaining intentional deferrals: `05_trivariate_three_asset.ipynb`

## Audit notes (2026-07-28)

- Margrabe / Stulz / MC / best-of covered; trivariate deferred (need 3rd underlier).
