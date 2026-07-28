# Squeezeometric — GEX / VEX Implied Order Book

**PDF:** `Squeezeometric.pdf` (12 pp.; GEX Ed. / Squeeze Metrics-style note on SPX dealer gamma & vanna).  
**pypdf status:** text layer OK (mixed layout / figures).

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; **eapi** for GEX/VEX / IV proxies). SPX dealer-hedging thesis → crypto options market as **proxy**; document translation.

---

## Claims map (note → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Options ≈ complex order type; dealer **delta-hedges** shape the book | pp. 1–3 | eapi strip → dealer γ/vanna sketch vs spot |
| **GEX**: delta sensitivity to spot; positive GEX adds liquidity / damps RV | pp. 3–5 | Sum of BS γ near spot; compare to trailing RV |
| GEX rarely deep-negative historically (equity claim) | p. 5 | Sign of net γ on BTC smoke snapshot |
| Higher GEX ↔ tighter close-to-close returns | p. 5 | |RV| vs γ proxy (smoke scatter if multi-window) |
| IV↑ moves γ toward zero; **VEX** = Δ-sensitivity to IV | pp. 6–8 | BS vanna by strike; VEX sign by moneyness |
| Customer short OTM puts / long OTM puts → unstable VEX loops | pp. 8–10 | OTM put wing vanna; IV−RV as stress |
| **GEX+** = GEX + VEX; conditional liquidity map / GIV | pp. 9–11 | Combine γ + vanna scores; shock scenarios |
| Sold-put feedback: IV↑ withdraws liquidity when puts go ITM | pp. 10–12 | Stress path: spot↓ + IV↑ vs hedge-flow sign |

---

## Section map (PDF pages)

| PDF p. | Content |
|---|---|
| 1–2 | Limit order book / options as order type; SPX dealer positions |
| 3–4 | Charm discarded; **GEX** & **VEX**; BS delta bump example |
| 5 | GEX history claim; GEX vs 1d returns scatter |
| 6–8 | IV↔GEX; vanna mechanics; VEX history / crash episodes |
| 9–10 | **GEX+**; sold-put feedback loop |
| 11–12 | Conditional liquidity / GIV map; ironies of put buying/selling |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_GEX_Implied_Order_Book.ipynb`** | Dealer γ (GEX) strip → implied hedge book | pp. 3–5 | Vision **`trades`** + eapi |
| **`02_VEX_Vanna_Liquidity.ipynb`** | Vanna / VEX by moneyness; IV stress | pp. 6–8 | eapi + RV |
| **`03_GEX_Plus_Conditional_Map.ipynb`** | GEX+ combo; spot/IV shock scenarios | pp. 9–11 | eapi + trades |
| `04_Sold_Put_Feedback_Loop.ipynb` **done** | ITM put / IV↑ dealer sell loop | pp. 10–12 | longer history |
| `05_GIV_vs_RV.ipynb` **done** | Gamma-implied vol vs delivered RV | p. 11 | multi-day |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke). (`smoke` OK).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; short caches (**≤1–3 days**); use longer 1m parquet when present
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not invent SPX-panel claims; crypto is a **proxy market**
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- GEX / VEX / GEX+ / sold-put loop / GIV vs RV covered — solid for note.
