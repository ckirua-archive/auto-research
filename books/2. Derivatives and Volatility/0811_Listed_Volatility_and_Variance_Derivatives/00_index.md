# Listed Volatility and Variance Derivatives — Yves Hilpisch (Wiley, 2017)

**PDF:** `0811_Listed Volatility and Variance Derivatives_ A Python-based Guide.pdf` (357 pages; text layer OK).  
**pypdf status:** chapter bookmarks are DOI-style filenames; TOC recovered from Contents pages (pp. v–ix).

Empirics use **Binance USDM BTCUSDT** + **eapi** option marks as crypto proxies for EURO STOXX 50 / VSTOXX / Eurex variance products covered in the book.

---

## Claims map (book → research questions)

| Claim / theme | Where in book | Empirical angle (BTCUSDT) |
|---|---|---|
| Volatility vs variance as tradeable asset classes | Ch 1 | RV cones vs ATM IV; vol-of-vol proxies |
| **Model-free replication** of variance (log contract / OTM strip) | **Ch 3** | Discrete OTM strip on eapi → synthetic var strike |
| Spot–vol correlation & constant-proportion vol strategies | Ch 4 | BTC return vs trailing RV / IV |
| Volatility-index construction from options | Ch 5 | Crypto VIX-style index from eapi strip |
| Vol-derivative valuation / SRD calibration | Ch 6–7 | Simple mean-reverting vol vs ATM IV path |
| **Realized variance & variance swaps** | **Ch 9** | Discrete RV vs fair var from options |
| Variance futures / settlement mechanics | Ch 10–11 | Accumulating RV vs fixed strike P&L |
| DX / SRJD modeling | Ch 12–14 | Skip for smoke; planned later |

---

## Chapter map (TOC)

### Part I — Introduction to Volatility and Variance
| Ch | Title | book p. |
|---|---|---|
| 1 | Derivatives, Volatility and Variance | 3 |
| 2 | Introduction to Python | 17 |
| 3 | **Model-Free Replication of Variance** | 55 |

### Part II — Listed Volatility Derivatives
| Ch | Title | book p. |
|---|---|---|
| 4 | Data Analysis and Strategies | 71 |
| 5 | VSTOXX Index | 95 |
| 6 | Valuing Volatility Derivatives | 129 |
| 7 | Advanced Modeling of the VSTOXX Index | 179 |
| 8 | Terms of the VSTOXX and its Derivatives | 221 |

### Part III — Listed Variance Derivatives
| Ch | Title | book p. |
|---|---|---|
| 9 | **Realized Variance and Variance Swaps** | 229 |
| 10 | Variance Futures at Eurex | 251 |
| 11 | Trading and Settlement | 269 |

### Part IV — DX Analytics
| Ch | Title | book p. |
|---|---|---|
| 12–14 | DX overview / SRD / SRJD | 283+ |

---

## Planned Focus+Extract notebooks

| Notebook | Theme | Primary chapters | Data |
|---|---|---|---|
| **`01_model_free_variance_replication.ipynb`** | Log-contract / OTM strip → synthetic variance | Ch 3 | eapi marks |
| **`02_realized_variance_swaps.ipynb`** | Discrete RV vs fair var; var-swap P&L sketch | Ch 9 | 1m klines + eapi |
| **`03_vol_index_spot_correlation.ipynb`** | Vol-index proxy & spot–vol correlation (Ch 4/5) | Ch 4–5 | 1m + eapi |
| `04_variance_future_settlement.ipynb` **done** | Accumulating RV vs strike | Ch 10–11 | 1m |
| `05_srd_vol_mean_reversion.ipynb` **done** | Square-root diffusion toy on ATM IV | Ch 6–7 | eapi time series / RV |
| `06_constant_proportion_vol.ipynb` **done** | CPPI-style vol allocation | Ch 4 | 1m |

**Smoke set (this workspace):** notebooks **01+** executed with short lookbacks (new NBs included in smoke).

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer cached `data/BTCUSDT_*`; on miss download **≤2–3 days** Vision trades / few days 1m
- Annualize with **365** (crypto); book uses equity calendars — note translation
- Do not modify sibling book folders

## Audit notes (2026-07-28)

- Parts I–III (model-free var, vol index, RV swaps, futures settlement, SRD, CPPI) covered.
- Deferred Part IV DX / SRJD analytics (Ch 12–14) — institutional Python DX stack; not crypto-native.
