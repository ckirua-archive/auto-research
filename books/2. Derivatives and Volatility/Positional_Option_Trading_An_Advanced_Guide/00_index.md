# Positional Option Trading — Euan Sinclair

**PDF:** `Positional Option Trading An Advanced Guide.pdf` (264 pp.; Euan Sinclair; Wiley Trading, ~2020; calibre export).  
**pypdf status:** text layer OK (ebook conversion); cover page empty.

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; **eapi** for IV / variance-premium / structure proxies). Equity/index examples → crypto proxy; document translation.

---

## Claims map (book → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Edge requires a **forecast**; model vs situational vol forecasts | Ch 3 | EWMA/GARCH-ish RV vs eapi ATM IV |
| **Variance premium**: IV tends to exceed subsequent RV | Ch 4 | IV² − RV sign/size on smoke window |
| Positive EV trades: overnight / weekend / vol-of-vol premia | Ch 5 | Intraday vs overnight RV; weekend RV gap |
| Structure choice: straddles/strangles/flies given IV view | Ch 6 | Synthetic short straddle/strangle P&L vs RV |
| Directional options ≠ BSM “direction doesn’t matter” for **subjective** pricing | Ch 7–8 | Skew / risk-reversal proxy from eapi |
| Sizing: Kelly under non-normal / uncertain params | Ch 9 | Simple Kelly on RV-edge smoke P&L |

---

## Chapter map (PDF page ≈ book page + ~1)

| PDF p. | Chapter |
|---|---|
| 2–8 | TOC / lists |
| ~23 | Ch 1 Options summary |
| ~34 | Ch 2 EMH & limitations |
| ~52 | **Ch 3** Forecasting volatility |
| ~63 | **Ch 4** The variance premium |
| ~78 | Ch 5 Finding +EV trades |
| ~106 | **Ch 6** Volatility positions |
| ~136 | Ch 7 Directional option trading |
| ~148 | Ch 8 Directional strategy selection |
| ~170 | Ch 9 Trade sizing (Kelly) |
| ~199 | Ch 10 Meta risks |
| ~end | Appendices / refs |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_RV_Forecast_vs_IV.ipynb`** | EWMA RV forecast vs ATM IV as predictor | Ch 3 | Vision **`trades`** → 1m/1h; eapi |
| **`02_Variance_Premium_BTC.ipynb`** | IV² − realised variance premium | Ch 4 | trades + eapi |
| **`03_Short_Straddle_Strangle_PnL.ipynb`** | Short vol structure P&L vs delivered RV | Ch 6 | trades + eapi marks |
| `04_Overnight_Weekend_Premia.ipynb` **done** | Overnight / weekend RV edges | Ch 5 | longer 1m |
| `05_Kelly_Sizing_Vol_Edge.ipynb` **done** | Kelly on vol-edge returns | Ch 9 | longer history |
| **`06_Directional_Debit_Credit.ipynb`** | Directional debit call vs spot; IV-regime filter | Ch 7–8 | 1m + eapi |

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

- Added `06_Directional_Debit_Credit.ipynb` for Ch 7–8 directional chapters (was MISSING).
- Deferred: Ch 1–2 intro/EMH, Ch 10 meta-risks (ops/psychology; light empirics).
