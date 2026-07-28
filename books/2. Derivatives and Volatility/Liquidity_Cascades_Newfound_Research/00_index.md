# Liquidity Cascades — Newfound Research

**PDF:** `Liquidity_Cascades_-_Newfound_Research.pdf` (19 pp.; Newfound Research LLC, ~2020).  
**Subtitle:** *The Coordinated Risk of Uncoordinated Market Participants*.  
**pypdf status:** text layer present but **space-stripped** (OCR/export artifact) — section map recovered by reading glued headings + figures.

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; **eapi** for dealer-gamma / IV–liquidity proxies). Equity/S&P500 “keystone” thesis → crypto single-name / index hybrid proxy; document translation.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Drawdowns from **endogenous** liquidity cascades, not only exogenous shocks | Intro; Flash Crash / Volmageddon / Mar-2020 | Spot returns + signed-flow bursts during RV spikes |
| Fed / risk-seeking + **vol-targeting / leverage** → pro-cyclical de-risking | “Market held aloft…”; non-linear response | Synthetic vol-target leverage path; forced de-lever when RV↑ |
| Passive / basket trading + thin depth → feedback loops | Passive mandates; HFT “ghost” liquidity | Impact of signed volume vs RV; liquidity stress proxies |
| **Dealer / systematic hedging** is convex; demand liquidity as markets fall | “Insufficient liquidity…”; Appendix A | eapi gamma sketch; IV↑ when RV/flow stress rises |
| VIX ≈ volatility **and** liquidity cost of hedging | Keystone S&P500 discussion | eapi ATM IV vs contemporaneous RV / flow |
| Daedalus: diversify hedges across melt-down / melt-up / prolonged decline | Path of Daedalus; Figs 19–21 | Simple regime labels on BTC return path (smoke) |

---

## Section map (PDF pages)

| PDF p. | Section |
|---|---|
| 1–2 | Title / Sornette epigraph |
| 3 | **Introduction** — Market Incentive Loop |
| 4–5 | Central banks / risk recruitment / non-linear de-risking |
| 5–8 | Active influence of **passive** mandates; basket pricing |
| 8–11 | Insufficient liquidity & **convex hedging**; levered ETPs; S&P keystone |
| 11–12 | Icarian trades / Path of Daedalus |
| 13–14 | Hedge classifications; hypothetical Daedalean portfolio |
| 15–16 | Portents of an unwind; balance of opposites |
| 17–18 | Appendix A (dealer γ); Appendix B (annual returns) |
| 19 | Disclosures |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_Vol_Target_Delever_Cascade.ipynb`** | Vol-target leverage path; cascade when RV spikes | Intro; non-linear response; Fig 14–15 | Vision **`trades`** → 1m/1h |
| **`02_Dealer_Gamma_Hedging_Pressure.ipynb`** | Dealer γ / IV as liquidity cost | App. A; keystone / VIX-as-liquidity | eapi marks + RV |
| **`03_Liquidity_Stress_Signed_Flow.ipynb`** | Signed-flow bursts vs returns in stress | HFT liquidity; cascade intro | Vision **`trades`** + `trade_signs` |
| `04_Regime_Hedge_Mix.ipynb` **done** | Melt-down / melt-up / prolonged labels | Daedalus; Figs 19–21 | longer 1m |
| `05_IV_vs_Flow_Stress.ipynb` **done** | Forecast IV from flow/RV stress | Fig 22–23 analogues | eapi time series |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke). (`smoke` OK).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not invent equity-panel claims; crypto is a **proxy market**
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Vol-target cascade / dealer γ / flow stress / regime hedges covered — solid for note length.
