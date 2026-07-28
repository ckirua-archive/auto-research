# Model-Free Pricing and Hedging of Forward Starting Volatility Swaps — Frido Rolloos (2018)

**PDF:** `Model-Free Pricing and Hedging of Forward Starting.pdf` (8 pages; SSRN 3177299).  
**pypdf status:** text layer OK; short note (no chapter bookmarks) — TOC from §1–5 body.

Paper approximates fair **forward-starting volatility swap** strikes by the implied vol of a **cash forward-start** option at the **zero-vanna** (\(d_2=0\)) strike, and gives a self-financing hedge via **skew-adjusted zero-vanna straddles**. Empirics use **Binance USDM BTCUSDT** + **eapi** marks (no listed forward-start options — proxy with spot smile / forward RV).

---

## Claims map (paper → research questions)

| Claim / theme | Where | Empirical angle (BTCUSDT) |
|---|---|---|
| Spot vol-swap ≈ IV where BMS **vanna=volga=0** (\(d_2=0\)) | §1; Rolloos–Arslan 2017 | eapi smile → \(\Sigma_{d2}\) vs ATM |
| Cash FS option = BMS\((1,k,\Sigma^{FS})\) independent of \(S_t\) | §2 | Homogeneity check on eapi ATM strip |
| Gen. Hull–White → \(\mathbb{E}_t[\sigma_{T,T'}]\approx\Sigma^{FS}_{d2}\) | §3–4.1 | Forward RV vs zero-vanna IV |
| Hedge: dynamically trade ZV straddles with **skew-adjusted** notional | §4.2 eq (4.18) | Discrete straddle P&L vs forward-vol change |
| Limited options beat continuum strip for trading | §5 | Compare ZV proxy vs MFIV strip |

---

## Section map

| § | Title | PDF p. |
|---|---|---|
| 1 | Preliminaries (SV setup; spot ZV result) | 2 |
| 2 | Forward starting options (asset vs cash) | 2–3 |
| 3 | Generalised Hull–White for FS options | 3–4 |
| 4.1 | Pricing: \(\mathbb{E}[\sigma_{T,T'}]\approx\Sigma^{FS}_{d2}\) | 4–5 |
| 4.2 | Hedging via skew-adjusted ZV straddles | 5–7 |
| 5 | Concluding remarks | 7 |
| Refs | Rolloos–Arslan (Wilmott 2017) | 8 |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary sections | Data |
|---|---|---|---|
| **`01_zero_vanna_spot_proxy.ipynb`** | \(d_2=0\) strike / \(\Sigma_{d2}\) vs ATM on eapi | §1, §4.1 | eapi marks |
| **`02_forward_rv_vs_zv_iv.ipynb`** | Forward RV \([T,T']\) vs ZV IV proxy | §3–4.1 | Vision **`trades`** + 1m |
| **`03_skew_adjusted_straddle_hedge.ipynb`** | Skew factor \(1+\Sigma\tau\,\partial_k\Sigma\); straddle hedge | §4.2 | trades + eapi |
| `04_cash_vs_asset_fs_homogeneity.ipynb` **done** | Cash FS = BMS(1,k) homogeneity | §2 | eapi |
| `05_zv_vs_mfiv_strip.ipynb` **done** | ZV vol-swap vs OTM variance strip | §5 | eapi |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; fall back / extend with cached `data/BTCUSDT_*`; on miss download **≤1–3 days**
- Annualize with **365** (crypto)
- eapi OK when available; never block smoke if eapi is down
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- ZV / forward RV / skew hedge / homogeneity / MFIV covered — solid.
