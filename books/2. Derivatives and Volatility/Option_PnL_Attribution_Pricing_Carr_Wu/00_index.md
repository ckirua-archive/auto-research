# Option P&L Attribution and Pricing — Carr & Wu

**PDF:** `Option Profit and Loss Attribution and Pricing A New Framework.pdf` (63 pp.; Peter Carr & Liuren Wu; *Journal of Finance*, forthcoming / SSRN 3148796, ~2019).  
**pypdf status:** text layer OK (pdfTeX).

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; **eapi** for IV surface / ATM–smile proxies). Equity SPX empirics in §IV → crypto single-name options proxy; document translation.

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Short-horizon option P&L via **BMS** Taylor: θ, Δ, ν, Γ, volga, vanna | §I, eq. (2) | Discrete BMS greeks on eapi ATM; attribute 1m/1h P&L |
| No dynamic arb ⇒ fair IV balances θ vs γ/vega/volga/vanna moments | §II, Thm 1 / eq. (6)–(7) | Compare BMS θ to expected Γ·σ² + … on smoke path |
| Fair \(I^2\) ≈ σ² + corrections for μ, ω², γ (I vs A ATM) | §II–III | eapi ATM IV² vs realised σ²; residual as “IV premium” |
| ATM IV **term-structure slope** encodes common μ drift | §III.A, Prop 1 | eapi nearby expiries → TS slope vs subsequent IV change |
| Local smile → common ω², γ via regression on \(z_\pm\) | §III, Prop 2 | Cross-section of eapi marks around ATM |

---

## Section map (PDF pages ≈ printed)

| PDF p. | Section |
|---|---|
| 1–7 | Title / abstract / intro (top-down vs bottom-up) |
| 8–10 | **§I** P&L attribution via BMS (eq. 1–2) |
| 10–14 | **§II** Risk-neutral expectation; Thm 1; fair IV |
| 14–17 | **§III** Commonality; ATM TS; smile Prop 1–2 |
| 18–39 | **§IV** SPX empirics / trading applications |
| 40–44 | **§V** Implications & limitations |
| 45–47 | **§VI** Conclude |
| 48+ | References |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_BMS_PnL_Attribution_Greeks.ipynb`** | Discrete BMS Taylor P&L (Δ, ν, Γ, vanna, volga) | §I eq. (2) | Vision **`trades`** + eapi |
| **`02_Fair_IV_Moment_Pricing.ipynb`** | Thm 1 balance; IV² vs RV + moment corrections | §II | trades → RV; eapi ATM |
| **`03_ATM_TS_Smile_Commonality.ipynb`** | TS drift μ; smile ω²/γ sketch | §III Prop 1–2 | eapi marks |
| `04_Floating_IV_Change_Series.ipynb` **done** | Fixed-contract vs floating IV changes | §IV.A | longer eapi history |
| `05_Smile_Moment_Trading.ipynb` **done** | Trade RV/ω² forecasts vs smile-implied | §IV | longer 1m + eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke). (`smoke` OK).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto); paper uses equity business-day SPX
- eapi OK when available; never block smoke if eapi is down
- Do not invent SPX-panel claims; crypto is a **proxy market**
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- BMS attribution / fair IV / TS-smile / floating IV / moment trading covered — solid.
