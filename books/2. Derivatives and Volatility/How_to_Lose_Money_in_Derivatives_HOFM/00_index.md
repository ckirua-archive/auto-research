# How to Lose Money in Derivatives — Lleo & Ziemba (HOFM Ch 22)

**PDF:** `How to lose money in derivatives HOFM 5.pdf` (62 pp.; World Scientific *Handbook of Futures Markets*, Ch 22, pp. 689–750).  
**Authors:** Sebastien Lleo & William T. Ziemba (2015).  
**pypdf status:** text layer OK; no bookmarks — section map recovered from body headings.

Empirics use **Binance USDM BTCUSDT** via `papers/_utils` (prefer Vision **`trades`**; 1m klines / eapi as needed). Case studies are equity/FX/energy hedge-fund disasters — notebooks document the crypto proxy translation.

---

## Claims map (chapter → research questions)

| Claim / theme | Where in chapter | Empirical angle (BTCUSDT) |
|---|---|---|
| Derivative disasters share **over-betting** + missing bad scenarios | Opening; Figlewski taxonomy | Leverage / notional vs capital; Kelly vs over-Kelly growth |
| **Kelly / fractional Kelly**; over-bet = right of full Kelly | §7 How over-betting occurs; Fig 22.1 | Growth-rate curve on BTC return samples; ruin proxies |
| **Short vol** + forced liquidation (Niederhoffer puts; Barings) | Cases; forced liquidation §4 | Short ATM straddle / OTM puts; gap + signed-flow bursts |
| Concentration / undiversified book (Amaranth gas; LTCM) | Amaranth; LTCM sections | Single-factor exposure; crash scenario P&L |
| Incentives push doubling-up after losses | Abstract; SocGen / rogue themes | Path of “add risk after drawdown” vs cut |
| Lessons: do not over-bet; diversify across scenarios; plan for extremes | Closing | Position-size stress vs short smoke window |

---

## Chapter map (this PDF = single chapter)

| Section | Theme | book p. (approx) |
|---|---|---|
| Taxonomy 1–7 | Hedge, counterparty, speculation, forced liq, risk misunderstanding, high return↔risk, over-betting | 690–694 |
| LTCM | Convergence book, leverage, Russia 1998 | 695–699 |
| Niederhoffer | Short puts / imported crash; Matador / Manchester | 699–710 |
| Amaranth | Natural-gas concentration, stack hedge | 710–726 |
| Société Générale | Rogue trading / controls | 727–730 |
| Subprime / Lehman / banks | Contagion, leverage | 731–748 |
| Closing lessons | Same recipe: over-bet + undiversified + bad scenario | 748–750 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_Overbetting_Kelly_Growth.ipynb`** | Kelly growth vs over-betting; leverage ruin | §6–7; Fig 22.1; LTCM lessons | Vision **`trades`** → 1h returns |
| **`02_Short_Vol_Forced_Liquidation.ipynb`** | Short vol / gap liquidation (Niederhoffer) | §4; Niederhoffer case | trades gaps + eapi marks |
| **`03_Concentration_Crash_Scenarios.ipynb`** | Undiversified exposure; crash P&L (Amaranth/LTCM) | Amaranth; LTCM; closing | 1m / trades; scenario shocks |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto)
- Do not invent claims not in Lleo–Ziemba; crypto is a **proxy market**
- Do not modify sibling book folders

## Audit notes (2026-07-27)

- Complete at 01–03; no further planned notebooks.

## Audit notes (2026-07-28)

- Single-chapter PDF; 01–03 cover over-betting / short-vol liquidation / concentration — complete.
