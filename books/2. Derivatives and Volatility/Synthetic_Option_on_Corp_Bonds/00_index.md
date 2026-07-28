# Synthetic Options and Implied Volatility for the Corporate Bond Market

**PDF:** `Synthetic Option on Corp Bonds.pdf` (51 pp.; Chen–Doshi–Seo, Oct 30, 2021).  
**Full title:** *Synthetic Options and Implied Volatility for the Corporate Bond Market*.  
**pypdf status:** text layer OK (academic PDF).

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; **eapi** for model-free IV / VRP proxies). Corp-bond / CDX-swaption construction → crypto listed options as **methodological proxy**; document translation (no CDX panel here).

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| No traded corp-bond index options → synthesise via **CDX swaptions** | §1–2 | eapi European strip as traded-option laboratory |
| Synthetic FRN / CDX upfront maps to a **bond price index** | §2.1–2.2 | Spot/futures price path as index proxy |
| Receiver/payer swaptions replicate bond **puts/calls** | §2.3 | OTM put/call strip spanning payoffs |
| **CBVIX**-style model-free vol from synthetic options | §4.1.1 | Discrete MFIV / log-contract on eapi |
| Physical RV + **variance risk premium** time series | §4.1.2–4.1.3 | IV² − RV; sign/size on smoke window |
| VRP predicts future bond/equity returns (paper) | §4.1.3 | Smoke: VRP vs next-horizon BTC return |
| Higher moments / pricing kernel from OTM strip | §4.2–4.3 | Skew / kurtosis proxies from wings |
| Implications for **credit risk models** | §5 | Document only — no structural CDS fit in smoke |

---

## Section map (PDF pages)

| PDF p. | Section |
|---|---|
| 1 | Title / abstract |
| 2–6 | **§1** Introduction |
| 7–14 | **§2** Constructing options on a corp-bond index (2.1–2.3) |
| 15–16 | **§3** Data |
| 17–28 | **§4** Option-implied risk (CBVIX, RV, VRP, higher moments, kernel) |
| 29–31 | **§5** Implications for credit risk models |
| 32 | **§6** Conclusion |
| 33–51 | Tables / figures / refs (approx.) |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_Synthetic_Payoff_Replication.ipynb`** | Span put/call payoffs from listed strip (synth-option idea) | §2.3 | Vision **`trades`** + eapi |
| **`02_Model_Free_CBVIX_Proxy.ipynb`** | Discrete MFIV / CBVIX analogue | §4.1.1 | eapi OTM strip |
| **`03_VRP_Return_Predict_Smoke.ipynb`** | VRP = Q-var − RV; next-horizon return | §4.1.3 | trades + eapi |
| `04_Higher_Moments_Wings.ipynb` **done** | RN skew/kurtosis from strip | §4.2 | denser surface |
| `05_Kernel_Proxy.ipynb` *(deferred — denser surface needed)* | Implied pricing-kernel sketch | §4.3 | longer history |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke). (`smoke` OK).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not invent CDX / corp-bond panel claims; crypto is a **proxy market**
- Do not modify sibling book folders

## Audit notes (2026-07-27)

- Deferred (cap): `05_Kernel_Proxy.ipynb` — needs denser surface history.
- Remaining intentional deferrals: `05_Kernel_Proxy.ipynb`

## Audit notes (2026-07-28)

- Synth replication / MFIV / VRP predict / higher moments covered; kernel deferred; credit-model fit deferred (non-crypto).
