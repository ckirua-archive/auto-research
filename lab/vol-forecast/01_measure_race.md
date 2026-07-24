# Measure race — BTCUSDT (Vision trades → 5s)

**Verdict.** On this short Vision sample, **5-minute RV is “good enough” as a level QV proxy**: mean `RV_5` sits within ~1% of mean `TSRV_5` and within ~4% of mean Parzen `RK`. Among the headline family `{RV_5, MedRV_5, TSRV_5, RK}`, **lead-proxy QLIKE ranks `MedRV_5` ≺ `TSRV_5` ≺ `RK` ≺ `RV_5`** (lower loss better). That ordering is descriptive only (two lead day-pairs) — not MCS / Romano–Wolf.

---

## Setup

| Item | Choice |
|---|---|
| Symbol | Binance USD-M **BTCUSDT** |
| Source | Vision **`trades`** (every fill) via `vf.bars.load_uhf_last_price` |
| Grid | Last price → **5s** (`freq="5s"`) |
| Cache | `data/BTCUSDT_trades_20260721_20260724.parquet` (no download) |
| Sample | **2026-07-21 … 2026-07-23** UTC (3 complete days; ~17 278 bars/day) |
| Panel | `vf.panel.daily_measure_panel` @ `freqs_min=(1, 5, 15)` + Parzen RK (`H*` heuristic) |
| Eval | `vf.eval.lead_proxy_loss` — mean QLIKE of day-\(t\) measure vs **lead** robust consensus \(\theta_t=\mathrm{mean}\{RV_5,MedRV_5,TSRV_5\}_{t+1}\) |
| Lib | `PYTHONPATH=lab/vol-forecast`, repo `.venv` |

Measures return **daily QV (variance)** on log-prices, not annualized vol. Display vols below use \(\sqrt{365\cdot}\).

RK bandwidth: day-wise \(\hat H^\*\) ≈ **72–76** on ~17 k five-second returns (`vf.kernels.choose_bandwidth`); noise \(\hat\omega^2\) is small relative to sparse IV (liquid USDM).

---

## Daily panel (levels)

| UTC day | `RV_5` | `MedRV_5` | `TSRV_5` | `RK` | `RV_5`/`TSRV_5` | `RK`/`TSRV_5` |
|---|---:|---:|---:|---:|---:|---:|
| 2026-07-21 | 2.27e-4 | 1.99e-4 | 2.15e-4 | 2.16e-4 | 1.05 | 1.01 |
| 2026-07-22 | 1.91e-4 | 1.71e-4 | 2.00e-4 | 2.07e-4 | 0.96 | 1.03 |
| 2026-07-23 | 1.88e-4 | 1.87e-4 | 1.97e-4 | 2.06e-4 | 0.95 | 1.04 |
| **Mean** | **2.02e-4** | **1.86e-4** | **2.04e-4** | **2.10e-4** | **0.99** | **1.03** |

Mean annualized vol from `TSRV_5`: ≈ **27.3%**. Mean `RV_1` is ~15% higher than `TSRV_5` (fine-grid inflation); `RV_15` sits ~7% below.

---

## Ranking vs lead robust proxy

Proxy set (Patton-style, LPS notebook convention): **`{RV_5, MedRV_5, TSRV_5}`**. Loss = mean QLIKE over the **two** lead pairs \((t\to t+1)\). Full panel ranking (ascending loss):

| Rank | Estimator | Lead-proxy QLIKE |
|---:|---|---:|
| 1 | `RV_15_ss` | 0.00035 |
| 2 | `TRV_1` | 0.00064 |
| 3 | `TSRV_15` | 0.00113 |
| … | … | … |
| | **`MedRV_5`** | **0.00412** |
| | **`TSRV_5`** | **0.00516** |
| | **`RK`** | **0.00650** |
| | **`RV_5`** | **0.00851** |
| | `RV_1` | 0.0332 |

**Headline family (what the memo cares about):**

\[
\mathrm{MedRV}_5 \;\prec\; \mathrm{TSRV}_5 \;\prec\; \mathrm{RK} \;\prec\; \mathrm{RV}_5
\]

on lead-proxy QLIKE. Coarser / jump-truncated columns (`RV_15_ss`, `TSRV_15`, `TRV_*`) can look even better here, but with \(n_{\mathrm{lead}}=2\) those gaps are not stable.

---

## Signature-plot takeaway

Classic signature plot: naive RV vs sampling frequency should fall as microstructure noise fades, then flatten near “true” QV; TSRV / RK should sit on that plateau.

On **this** BTCUSDT 5s sample:

1. **`RV_5` ≈ `TSRV_5` ≈ `RK` in level** (ratios ≈ 0.99 / 1.03 to `TSRV_5`). Five-minute RV already lands on the noise-robust plateau — no large equity-style gap that would force kernels for level measurement.
2. **`RV_1` is elevated** (~1.15× `TSRV_5`): sub-minute sampling still picks up noise; prefer ≥5m or TSRV/RK if using fine grids.
3. **MedRV / BPV** run a bit below `TSRV_5` (jump truncation) — useful when jumps are the concern, not required to “fix” 5m RV for average QV on these three quiet-ish days.

**Practical call for Phase 1 forecasts:** use **5-minute RV** (or the lead consensus of `{RV_5, MedRV_5, TSRV_5}`) as the daily QV target. TSRV/RK are useful diagnostics and robustness checks, not mandatory replacements on liquid USDM at 5s→5m.

---

## Crypto / inference caveats

- **Short sample.** Three UTC days → two lead pairs. Rankings among close competitors are noisy; do **not** treat the QLIKE order as a formal horse-race winner.
- **No MCS / Romano–Wolf / DM.** Descriptive lead-proxy QLIKE only (API contract + research map).
- **Proxy circularity.** Members of `{RV_5, MedRV_5, TSRV_5}` help define \(\theta_{t+1}\); LPS-style inclusion is intentional but softens contrasts inside the proxy set.
- **Not TAQ.** Vision trades → 5s last price is not millisecond cleaning / quote filters; bandwidth lore transfers loosely.
- **UTC day cuts** on 24/7 crypto are calendar artifacts; overnight equity analogies do not apply.
- **Quiet window.** Mid–late July 2026 levels (~27% ann.) are one regime; jump-heavy weeks could widen MedRV vs RV gaps.

---

## Repro sketch

```bash
cd /path/to/auto-research
PYTHONPATH=lab/vol-forecast .venv/bin/python - <<'PY'
from datetime import date
from pathlib import Path
from vf import load_uhf_last_price, log_prices, daily_measure_panel, lead_proxy_loss

grid, source = load_uhf_last_price(
    "BTCUSDT", date(2026, 7, 21), date(2026, 7, 24),
    freq="5s", data_dir=Path("data"), force=False,
)
assert source == "trades"
y = log_prices(grid.price)
panel = daily_measure_panel(y, grid.times, freqs_min=(1, 5, 15))
print(lead_proxy_loss(panel, ["RV_5", "MedRV_5", "TSRV_5"]))
PY
```

---

## Next

- Forecast memo `02_forecast_har.md`: chronological OOS with this QV target (HAR vs AR(1) / ridge).
- Longer Vision history before claiming anything beats 5m RV in a statistical sense.
- Batch 4 (jumps / PDV / ML Reg II / wavelet) deferred.
