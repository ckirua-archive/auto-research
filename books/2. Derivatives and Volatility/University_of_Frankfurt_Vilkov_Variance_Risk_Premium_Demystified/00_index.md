# Variance Risk Premium Demystified — Grigory Vilkov

**Working paper** (University of Frankfurt / SSRN 891360) · First version Jul 2005 · this version **8 May 2008** · **32 PDF pages** · colocated PDF:
`University_of_Frankfurt_Vilkov_Variance_Risk_Premium_Demystified.pdf`

Deep-research workspace: **Rich Focus+Extract** notebooks on **BTCUSDT**
(Binance USDM Vision `trades` / `1m` via `papers/_utils`; **eapi** Europeans for IV / synthetic VRP).
Not a page-by-page rewrite — each notebook maps a *claim cluster* to runnable empirics.

Vilkov’s equity results use OptionMetrics + CRSP (1996–2004). Crypto has no CRSP BTM/size panel;
we treat **BTCUSDT** as a *liquid single-name / crypto-index hybrid proxy* and document every translation.

---

## Paper arc (claims map)

| Claim | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| **VRP** ≈ short synthetic variance-swap return: \(E^Q[\sigma^2] - \sigma^2_{\mathrm{RV}}\) (excess return form \(E[\sigma^2]/E^Q[\sigma^2]-1\)) | §2.1 | eapi ATM / strip IV² vs forward RV |
| Model-free integrated variance under \(Q\) from OTM option continuum (Breeden–Litzenberger / Carr–Madan / Britten-Jones–Neuberger) | §2.1 | Discrete eapi strip MFIV proxy |
| Index VRP more negative than individual equity VRP (correlation risk) | §4.1 | BTC as “index-like” single underlier; compare ATM vs wing / vs RV |
| Cross-section: size / BTM / turnover sorted long–short VSW with SR ≈ 2.85 | §4.2 | *Planned* — no equity panel; document gap; turnover proxy via volume |
| At most **one** common PC ≈ market; residual stock vs variance nearly independent | §4.3 | Corr(returns, ΔRV / VRP) + PCA sketch on rolling windows |
| **Leverage effect** via VRP ↔ return–variance correlation; market explains little of total VRP | §4.4 | Rolling corr(r, ΔRV); sign vs short-vol P&L |
| Portfolio: add variance instruments — diversification beyond equity factors | §4.5 | Simple short-vol overlay vs BTC spot |

---

## TOC (PDF pagination = paper pages; no bookmarks)

| PDF p. | Section |
|---|---|
| 1 | Title / Abstract |
| 2–4 | **1 Introduction** |
| 4–8 | **2 Variance: what’s inside?** |
| 4–7 | 2.1 Variance Process and the Integrated Variance Proxy |
| 7–8 | 2.2 What Drives the Variance? |
| 8–10 | **3 Data Description** |
| 8–10 | 3.1 Option Data |
| 10 | 3.1.1 Stock Data |
| 10–17 | **4 Results and Discussion** |
| 10–11 | 4.1 Index vs. Individual Variance Risk Premium |
| 11–12 | 4.2 Individual Variance Swaps: Cross-sectional Analysis |
| 12–15 | 4.3 Individual Variance Swaps: Economic vs. Traditional Factors |
| 15–16 | 4.4 Individual Variance Risk Premium: Leverage Effect |
| 16–17 | 4.5 Implications for Portfolio Policy |
| 17–18 | **5 Conclusion** |
| 19–22 | References |
| 23–32 | Tables / Figures |

Key stylized numbers (paper, equity 1996–2004): index mean 30d VSW ≈ **−18.5%**/mo; individuals ≈ **−4.6%**/mo; index < individual in almost all years.

---

## Planned notebooks

| # | Notebook | Theme | Paper anchors | Status |
|---|---|---|---|---|
| 00 | `00_index.md` | TOC + claims + plan | — | **done** |
| 01 | `01_VRP_Definition_and_Sign.ipynb` | Define VRP / short VSW; IV²−RV sign & scale on BTC | §2.1, Abs | **smoke** |
| 02 | `02_Variance_Swap_Replication_Proxy.ipynb` | Discrete MFIV strip from eapi; replicate var-swap quote vs ATM² | §2.1, §3.1 | **smoke** |
| 03 | `03_Equity_vs_Crypto_VRP_Proxy.ipynb` | Equity index-vs-name facts → BTC proxy; leverage corr | §4.1, §4.4 | **smoke** |
| 04 | **done** `04_Forecasting_VRP.ipynb` | Predict IV−RV gap with lagged RV / return / volume | §2.2, §4 | **done** |
| 05 | **done** `05_Trading_Implications.ipynb` | Short-vol overlay / long–short VRP stance; portfolio §4.5 | §4.2, §4.5 | **done** |

### Empiric conventions (all notebooks)

- Symbol: **BTCUSDT** USDM; annualize **365** (crypto 24/7; paper equity uses calendar / OM 30d).
- Data: prefer Vision **`trades`** → 1m last; fall back / extend with cached **`1m`** klines under `data/`.
- Options: **eapi** mark IVs when live/cache available; never block if eapi is down.
- Smoke: short `LOOKBACK_DAYS` for trades; use longer 1m cache when present.
- Venv: `/home/dev/auto-research/.venv`
- Do **not** modify sibling folders (Natenberg, Trading Regime, Taleb).

---

## Workspace tree (target)

```
University_of_Frankfurt_Vilkov_Variance_Risk_Premium_Demystified/
  University_of_Frankfurt_Vilkov_Variance_Risk_Premium_Demystified.pdf
  00_index.md
  01_VRP_Definition_and_Sign.ipynb
  02_Variance_Swap_Replication_Proxy.ipynb
  03_Equity_vs_Crypto_VRP_Proxy.ipynb
```

## Audit notes (2026-07-28)

- VRP definition / replication / crypto proxy / forecast / trading implications covered — solid.
