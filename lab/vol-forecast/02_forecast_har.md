# Forecast horse race — HAR vs AR(1) vs ridge / KRR

**Verdict.** On chronological expanding OOS for next-day **`RV_5`**, **HAR wins on QLIKE** (mean loss **0.177** vs AR(1) **0.184**, ~**3.7%** lower). **AR(1) wins on MSE** by a similar margin (**0.965×** HAR). Notebook-default ridge / KRR on **raw** QV levels are mis-scaled and lose badly (~1.55× MSE, ~1.76× QLIKE); after train-median feature scaling they are **stable and near-HAR** but do **not** beat HAR on QLIKE. No MCS / Diebold–Mariano claims.

---

## Setup

| Item | Choice |
|---|---|
| Symbol | Binance USD-M **BTCUSDT** |
| Price path | Cached **1m** klines `close` (log-prices); `grid_seconds=60` |
| Cache | `data/BTCUSDT_1m_20260124_20260723.parquet` (no download) |
| Why not trades→5s | Vision `trades` / `aggTrades` caches cover only ~3 UTC days — too short for HAR month=22 |
| Daily target | Panel `RV_5` (5-minute RV on the 1m grid; `kn=5`). Robustness: same race on `TSRV_5` |
| Panel | `vf.panel.daily_measure_panel` → **180** UTC days (`2026-01-25` … `2026-07-23`) |
| Design | `vf.models.har_design` / `ar_design` → next-day lead \(y_t=\mathrm{RV}_{t+1}\); HAR windows 5 / 22 |
| OOS | `vf.eval.expanding_oos` + model factories; **`min_train=60`**; **98** OOS days on aligned designs (\(n=158\)) |
| Models | AR(1) OLS; HAR OLS; Ridge \(\alpha=3\); KRR RBF \(\alpha=0.1\), \(\gamma=0.05\) (LeBaron notebook defaults) |
| Lib | `PYTHONPATH=lab/vol-forecast`, repo `.venv` |

Measures / forecasts are **daily QV (variance)**, not annualized vol. Ranking criterion for the headline call is **QLIKE** (Patton / LPS-style variance loss); MSE reported for effect size.

`corr(RV_5, TSRV_5) ≈ 0.994` on this panel — target choice is not driving the horse race.

---

## OOS metrics (`RV_5` target)

Aligned HAR ∩ AR designs; expanding window from day 60.

| Model | MSE | vs HAR | QLIKE | vs HAR | \(n_{\mathrm{OOS}}\) |
|---|---:|---:|---:|---:|---:|
| **AR(1)** | **1.139e-7** | **0.965×** | 0.1840 | 1.039× | 98 |
| **HAR** | 1.180e-7 | 1.000× | **0.1771** | **1.000×** | 98 |
| Ridge (\(\alpha=3\), raw QV) | 1.826e-7 | 1.548× | 0.3121 | 1.762× | 98 |
| KRR (\(\alpha=0.1\), \(\gamma=0.05\), raw) | 1.825e-7 | 1.546× | 0.3119 | 1.761× | 98 |
| Ridge (\(\alpha=3\), train-median scaled) | 1.161e-7 | 0.983× | 0.1793 | 1.013× | 98 |
| KRR (same defaults, scaled) | 1.193e-7 | 1.011× | 0.1783 | 1.007× | 98 |

**Effect size (headline).** HAR vs AR(1): QLIKE **−3.7%** for HAR; MSE **+3.6%** (HAR worse). Ridge / KRR after scaling sit within ~1% of HAR QLIKE and do not displace it.

**Raw vs scaled regularizers.** LeBaron notebook features are **normalized / log-scaled** RV aggregates; applying the same \(\alpha,\gamma\) to raw \(10^{-4}\)-scale QV collapses ridge toward the intercept and leaves RBF KRR in a bad kernel-length regime. Train-median column scaling restores competitiveness — still no QLIKE win over HAR here.

---

## Robustness: `TSRV_5` target

Same protocol (\(n=158\), `min_train=60`, 98 OOS):

| Model | MSE | vs HAR | QLIKE | vs HAR |
|---|---:|---:|---:|---:|
| AR(1) | 6.835e-8 | 0.983× | 0.1958 | 1.074× |
| **HAR** | 6.950e-8 | 1.000× | **0.1822** | **1.000×** |
| Ridge / KRR (raw) | ~1.15e-7 | ~1.65× | ~0.320 | ~1.75× |
| Ridge / KRR (scaled) | ≈ HAR | ≈1.00× | 0.184–0.185 | 1.01× |

Same qualitative story: **HAR best QLIKE**; AR(1) slightly better MSE; scaled ridge/KRR ≈ HAR.

---

## Practical call

1. **Baseline for Phase 1 crypto RV forecasts:** keep **linear HAR** as the chronological OOS reference (QLIKE).
2. **AR(1)** is a strong, cheaper competitor on MSE; do not oversell multi-horizon HAR gains on short samples.
3. **Ridge / KRR** need feature scale (or log/normalized RV as in the paper notebook) before comparing; with that fix they are **stable** on this sample but **not** a clear improvement over HAR.
4. Prefer **`RV_5`** as the forecast target for continuity with the measure-race memo; `TSRV_5` is interchangeable here.

---

## Crypto / short-sample caveats

- **Sample power.** ~6 months of 1m bars → 180 panel days → 98 OOS forecasts after HAR burn-in. Equity KRR papers use years–decades; hyperparams and small QLIKE gaps are fragile.
- **Grid.** 1m klines (not Vision 5s trades) because UHF caches are too short for HAR(22). Sampling / noise profile differs from the measure-race 5s panel.
- **Inference.** Descriptive expanding OOS only — **no MCS, Romano–Wolf, or DM**. MSE vs QLIKE can disagree; we do not crown a single “winner” across both losses.
- **UTC calendar.** 24/7 crypto; day cuts are arbitrary. No overnight correction, funding seasonality, or vol-targeting economic eval in this memo.
- **KRR.** Defaults transferred from LeBaron equity/RV-norm setting; no grid search on this panel. “Stable” ≠ “tuned.”

---

## Repro sketch

```bash
cd /path/to/auto-research
PYTHONPATH=lab/vol-forecast .venv/bin/python
```

```python
from pathlib import Path
import numpy as np, pandas as pd
from vf import (
    daily_measure_panel, log_prices, har_design, ar_design,
    expanding_oos, har_model_factory, ar_model_factory,
    ridge_model_factory, krr_model_factory,
)

df = pd.read_parquet("data/BTCUSDT_1m_20260124_20260723.parquet")
close = pd.to_numeric(df["close"], errors="coerce").astype(float).dropna()
close = close[close > 0]
times = close.index.tz_convert("UTC").tz_localize(None).to_numpy("datetime64[ns]")
panel = daily_measure_panel(log_prices(close.to_numpy()), times, freqs_min=(5,), grid_seconds=60.0)
rv, dates = panel["RV_5"], panel["date"]
Xh, y, ih = har_design(rv, dates)
Xa, ya, ia = ar_design(rv, dates)
# align on ih ∩ ia, then:
oos_har = expanding_oos(y, Xh, har_model_factory, min_train=60)
oos_ar = expanding_oos(y, Xa, ar_model_factory, min_train=60)
```

Public re-exports used: `har_design`, `fit_har` / `har_model_factory`, `ar_design` / `ar_model_factory`, `ridge_model_factory`, `krr_model_factory`, `expanding_oos` (`vf/__init__.py`).
