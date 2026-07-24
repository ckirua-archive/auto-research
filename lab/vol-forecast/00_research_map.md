# Vol-forecast lab — research map

**Purpose.** This folder is a slow deep-dive workspace over `papers/vol-forecast/`. Source material stays in the paper notebooks (Focus+Extract + BTCUSDT empirics via Vision / eapi); lab notes here filter claims, methods, and crypto caveats into a reading map for future memos — not a rewrite of every cell.

**Shared empirics context (across notebooks).** Almost everything is adapted to **Binance USD-M BTCUSDT**. Many HF notebooks now use Vision `aggTrades` → **5-second** last prices (UM has no 1s klines); others still run on **1m** klines. Annualization is typically \(\sqrt{365\cdot\cdot}\) (24/7). Samples are short (~45–180 UTC days depending on cache); rankings are descriptive, not Romano–Wolf / MCS claims. Cached bars live under `papers/vol-forecast/data/`.

---

## Lab lib status

Reusable numpy-first package under [`vf/`](vf/) (`PYTHONPATH=lab/vol-forecast`, repo `.venv`). Contract: [`API_CONTRACT.md`](API_CONTRACT.md). Smoke: [`tests/test_measures_smoke.py`](tests/test_measures_smoke.py).

| Piece | Status |
|---|---|
| Bars / UHF load (`trades`→5s, aggTrades fallback) | Done — `vf.bars` |
| Measures + Parzen RK + day panel + lead-proxy QLIKE | Done — `vf.measures` / `kernels` / `panel` / `eval` |
| HAR / ridge / KRR + expanding OOS | Done — `vf.features` / `models` / `eval` |
| Measure-race memo | [`01_measure_race.md`](01_measure_race.md) — BTCUSDT trades 2026-07-21…23; **5m RV ≈ TSRV/RK in level**; lead-proxy ranks MedRV₅ ≺ TSRV₅ ≺ RK ≺ RV₅ (descriptive only) |
| Forecast memo | [`02_forecast_har.md`](02_forecast_har.md) — 180d 1m panel; **HAR best QLIKE** (0.177 vs AR 0.184); AR better MSE; ridge/KRR need scale |
| **Batch 4 deferred** | Jump-share / PDV / ML Reg II / wavelet — not in core Phase 1 |

---

## Landscape (taxonomy)

| Theme | Role in the stack |
|---|---|
| A. Realized measures & microstructure | Measure integrated QV; signature plots; noise / sampling |
| B. Classical OHLC & cones | Desk-style hist-vol; horizon distribution of realized vol |
| C. Jump / SV / drift structure | Separate jumps from continuous vol; regimes; mean pull |
| D. Higher moments & path dependence | Realized skew; pure PDV path states |
| E. Forecast horse races (HAR / ML) | Predict next-period RV from lagged measures / features |
| F. Random-walk diagnostics | Variance-ratio tests (efficiency / dependence, not forecasting) |

---

## A. Realized measures & microstructure

**Papers / notebooks**

- Liu–Patton–Sheppard → `papers/vol-forecast/Does_Anything_Beat_5Minute_RV.ipynb`
- Tauchen / Aït-Sahalia–Jacod TSRV → `papers/vol-forecast/15_TwoScaleRV.ipynb`
- BNHLS realized kernels → `papers/vol-forecast/Realized_Kernel.ipynb`
- Lunde RK recommendations → `papers/vol-forecast/RKernels_Recommend.ipynb`
- Dinolov HF survey (averaging vs filtering) → `papers/vol-forecast/HF_Volatility_Estimation_Methods.ipynb`

**Filtered takeaways**

- Equity/tick literature: **5-minute RV is hard to beat** as an estimator; sophisticated kernels / MSRV / RVac1 sometimes win on liquid assets; for *forecasting*, truncated / lower-frequency RV often wins (LPS 2012 claim).
- Notebooks implement a practical subset on a 5s (or 1m) grid: `RV_Δ`, subsampled RV, RVac1, TSRV, MedRV / BPV / TRV, Parzen RK; evaluate vs a **lead robust consensus proxy** (Patton-style), not true latent QV.
- **TSRV** de-biases fine-grid noise via subsampled coarse RV minus \(2n/k_n\,\hat\sigma_\chi^2\); signature plots should flatten vs naive RV as the gap grows. On liquid USDM, coarse 5-min RV is often already close to TSRV.
- **Realized kernels** (Parzen, \(H\propto n^{3/5}\)) target noise-robust QV; Lunde’s recommendation notebook horse-races Parzen+\(\hat H^\*\) vs other kernels / fixed \(H\). On 5s/1m crypto, \(\hat\omega^2\) is smaller than equity ticks → \(\hat H\) small → RK often near fine RV.
- Dinolov survey notebook adds a **Kalman efficient-price** stand-in for “filtering vs averaging” and Rogers–Satchell on 5m OHLC; full Bayesian SV+MCMC and OCHL PDE chapters are **out of scope**.

**Crypto / proxy caveats**

- Tick asymptotics and bandwidth rules transfer only loosely; no full TAQ cleaning pipeline.
- Short sample + lead-proxy losses ≠ formal MCS / Diebold–Mariano.

---

## B. Classical OHLC hist-vol & volatility cones

**Papers / notebooks**

- Bennett & Gil → `papers/vol-forecast/Measuring_Historic_Volatility.ipynb`
- Hodges & Tompkins → `papers/vol-forecast/Volatility_Cones.ipynb`

**Filtered takeaways**

- Desk estimators (C–C, EWMA, Parkinson, GK, RS, GKYZ, Yang–Zhang) use daily OHLC; paper prefers **YZ for small samples**, **close-to-close for large**; Parkinson/GK/RS understate vol when trading is discontinuous / jump-heavy.
- Notebook builds UTC daily OHLC from 1m bars, compares levels / correlations / signature vs window \(N\), and bridges to 5-min RV (integrated QV vs classical hist-vol).
- **Vol cones**: distribution of realized vol narrows with horizon \(h\); overlapping windows **down-bias** cross-sample var-of-vol; notebook applies Hodges–Tompkins \(A(h,n)\) adjustment (i.i.d. formula) and builds both C–C and RV cones.

**Crypto / proxy caveats**

- Equity “overnight” (~1/6 of variance) is weak on 24/7 crypto; UTC day cuts are arbitrary calendar artifacts.
- Cone papers assume multi-year samples; long-\(h\) edges here are truncated / heavily dependent overlaps.
- No implied-vol cone comparison (paper’s options-desk use case).

---

## C. Jumps, stochastic vol, and drift / regimes

**Papers / notebooks**

- Andersen–Benzoni–Lund (rates SV+jumps) → `papers/vol-forecast/Stochastic_Vol_Drift_Jumps.ipynb` *(no colocated PDF in folder; notebook cites ABL 2004)*
- Elliott–Hunter–Jamieson HMM → `papers/vol-forecast/Drift_and_Volatility_Estimation.ipynb`

**Filtered takeaways**

- ABL story (adapted): jumps relieve SV from fitting outliers and restore realistic vol persistence. Notebook: daily **RV vs BPV/TRV/MedRV**, ABDL-style jump \(z\)-test, EWMA “central tendency” + fast mean-pull, AR(1) on \(\log BPV\) vs \(\log RV\).
- Elliott et al.: discrete-time HMM on \((g_n,y_n)\) with EM filtering of drift **and** vol (continuous-time Girsanov cannot identify vol). Notebook: \(N=2\) regimes on non-overlapping 5-min returns; compare daily sum of filtered \(y^2\) to RV/TSRV baselines.

**Crypto / proxy caveats**

- Not full EMM/SNP (ABL) or \(N=4\) monthly equity/gold EM (Elliott); asset mismatch (T-bills / IBM ≠ BTC perps).
- Jump tests on 5-min grids still see microstructure; finite-activity asymptotics may be wrong for crypto.

---

## D. Higher moments & path-dependent volatility

**Papers / notebooks**

- Neuberger → `papers/vol-forecast/Realized_Skewness.ipynb`
- Guyon PDV → `papers/vol-forecast/Path_Dependent_Volatility.ipynb`

**Filtered takeaways**

- Neuberger: long-horizon skew is mostly **leverage** (return–future-variance covariation), not cubed short returns; Aggregation Property for realized third moment under martingale pricing. Notebook: Neuberger \(RV\), cubic \(K\), proxy \(RTM\) with **forward local RV** for \(\delta v^E\), \(RSC\), plus Amaya-style cubed-return RS.
- Guyon: \(\sigma_t=\sigma(t,S_t,X_t)\) via finite path variables; smile-complete with leverage \(l(t,S)\) + particle method. Notebook: **pure PDV only** (MA offset, range, ARCH state, Hobson–Rogers); historical “vol high when below MA” check; PDV features vs lagged RV for next-day RV forecast.

**Crypto / proxy caveats**

- No option surface → no entropy variance \(v^E\), no particle smile calibration, no forward-skew pricing.
- Daily HF skew ≠ paper’s monthly–annual leverage-dominated horizons; martingale bias (Prop. 7) ignored.

---

## E. Forecasting horse races (HAR / nonlinear / ML)

**Papers / notebooks**

- LeBaron KRR → `papers/vol-forecast/Forecasting_RV_Kernel_Ridge.ipynb`
- Carr–Wu–Zhang ML → `papers/vol-forecast/ML_Predict_Realized_Variance.ipynb`
- Tang–Tang–Sheng wavelet SVM → `papers/vol-forecast/Forecasting_Vol_Wavelet_SVM.ipynb`

**Filtered takeaways**

- **LeBaron:** RBF kernel ridge finds nonlinear structure in daily RV beyond linear HAR and Wang–Yang-style nonlinear HAR; modest economic gains in a vol-control rule. Notebook: abs-return RV @ 5-min, 60d norm (vs paper 250d), HAR / nonlinear HAR / ridge / KRR + AR(1); randomized CV **and** chronological expanding OOS.
- **Carr–Wu–Zhang:** on SPX options, Regression II (residual vs VIX*-style index) + Ridge/FNN lifts OOS \(R^2\). Notebook: **no options** — historic \(r\)/RV lags + HAR plug-in as “human index”; Linear / Ridge / RF / FNN; Reg I vs II; expanding-window OOS \(R^2\). Distinct from the KRR notebook.
- **Wavelet SVM:** paper’s multi-D orthonormal wavelet kernel beats RBF on GARCH/equity. Notebook: hourly RV (daily too thin); Mexican-hat product kernel + **DWT-SVR** stack as engineering proxies; NMSE / NMAE / hit rate vs naive.

**Crypto / proxy caveats**

- Sample power ≪ equity decades; hyperparams fragile; FNN can explode on tiny blocks.
- Option-index / tradability story is lost; HAR plug-in is not VIX*.
- Wavelet kernel is approximate; hourly clock changes the economic question.

---

## F. Random-walk / dependence diagnostics

**Papers / notebooks**

- Chen (Euro FX VR suite) → `papers/vol-forecast/Variance_Ratio_Tests.ipynb`

**Filtered takeaways**

- Lo–MacKinlay \(Z/Z^*\), Chow–Denning multiple VR, Wright ranks/signs. Paper: Euro/USD fails to reject RWH. Notebook: UTC daily \(q\in\{2,4,8,16\}\) plus intradaily 5-min VR; split-sample plots.

**Crypto / proxy caveats**

- Short daily span → weak power at large \(q\); microstructure can push short-lag \(VR<1\) without “inefficiency.”
- Rejecting RWH ≠ implementable alpha after costs/funding.

---

## Suggested deep-dive order

Work **measure → structure → forecast**, so later horse races inherit a chosen QV definition.

1. **Anchor estimator.** `Does_Anything_Beat_5Minute_RV.ipynb` + `15_TwoScaleRV.ipynb` — establish whether 5-min RV / TSRV is “good enough” on Vision 5s BTCUSDT; read signature plots before trusting any forecast target.
2. **Noise-robust alternative.** `Realized_Kernel.ipynb` then `RKernels_Recommend.ipynb` — when (if ever) Parzen+\(\hat H^\*\) diverges from RV₅ on this market.
3. **Survey glue.** `HF_Volatility_Estimation_Methods.ipynb` — one panel of averaging vs KF stand-in vs jump-robust measures.
4. **Jumps vs continuous.** `Stochastic_Vol_Drift_Jumps.ipynb` — jump share and whether \(\log BPV\) persistence looks cleaner than \(\log RV\).
5. **Forecast baseline.** `Forecasting_RV_Kernel_Ridge.ipynb` (HAR / nonlinear HAR / KRR) with chronological OOS as the serious check.
6. **ML residual framing.** `ML_Predict_Realized_Variance.ipynb` — Reg I/II with HAR index; only after (5).
7. **Side quests (as needed).** OHLC desk vol (`Measuring_Historic_Volatility`), cones (`Volatility_Cones`), skew (`Realized_Skewness`), pure PDV (`Path_Dependent_Volatility`), HMM regimes (`Drift_and_Volatility_Estimation`), wavelet SVR (`Forecasting_Vol_Wavelet_SVM`), VR tests (`Variance_Ratio_Tests`).

---

## Open questions / gaps vs classical equity vol-forecast literature

- **Options / IV / VRP.** No liquid SPX-style surface in these notebooks → no VIX* index, entropy variance, smile calibration, or IV→RV forecast races that dominate equity literature.
- **Sample length & inference.** Equity papers use years–decades + MCS / DM / Romano–Wolf; here descriptive lead-proxy and short expanding windows. Need longer Vision history before claiming “beats HAR.”
- **True tick microstructure.** Even with 5s last prices, not millisecond TAQ; optimal sampling, quote/trade cleaning, and \(\hat\omega^2\) magnitudes remain equity-calibrated lore.
- **Overnight / session effects.** Classical cones, YZ overnight terms, and open–close vol-control rules assume exchange calendars; crypto needs a different seasonality model (funding, UTC cuts, weekend liquidity).
- **Multivariate / portfolio RV.** Almost entirely single-name BTCUSDT; no covol / beta / spillover stack.
- **Economic evaluation.** Vol-targeting / utility metrics are illustrative only; no transaction-costed, funding-aware crypto trading layer tied to forecast winners.
- **Model class gaps.** Little classical GARCH/EGARCH/HEAVY as first-class notebooks; SV appears via jump-robust proxies and HMM, not full continuous-time SV estimation.
- **Missing colocated PDF.** `Stochastic_Vol_Drift_Jumps.ipynb` has no PDF in `papers/vol-forecast/` (ABL 2004 cited in-notebook only).

---

## Appendix — inventory (flat folder)

**Layout.** `papers/vol-forecast/` is flat (plus `data/` parquet caches). No theme subfolders.

| Notebook | Colocated PDF (approx. title) |
|---|---|
| `15_TwoScaleRV.ipynb` | `15_TwoScaleRV.pdf` |
| `Does_Anything_Beat_5Minute_RV.ipynb` | `Does Anything Beat 5-Minute RV.pdf` |
| `Drift_and_Volatility_Estimation.ipynb` | `DriftandVolatilityEstimationElliottHunterJamieson.pdf` |
| `Forecasting_RV_Kernel_Ridge.ipynb` | `Forecasting Realized Volatility with Kernel Ridge Regression.pdf` |
| `Forecasting_Vol_Wavelet_SVM.ipynb` | `Forecasting Volatility Based On Wavelet Support Vector Machine-przejrzane.pdf` |
| `HF_Volatility_Estimation_Methods.ipynb` | `VOLATILITY ESTIMATION METHODS FOR HIGH-FREQUENCY.pdf` |
| `Measuring_Historic_Volatility.ipynb` | `measuring_historic_volatility.pdf` |
| `ML_Predict_Realized_Variance.ipynb` | `Using Machine Learning to Predict Realized Variance.pdf` |
| `Path_Dependent_Volatility.ipynb` | `PATH-DEPENDENT VOLATILITY.pdf` |
| `Realized_Kernel.ipynb` | `RealizedKernel.pdf` |
| `Realized_Skewness.ipynb` | `REALIZED SKEWNESS.pdf` |
| `RKernels_Recommend.ipynb` | `RKernels_recommend_v01.pdf` |
| `Stochastic_Vol_Drift_Jumps.ipynb` | *(none in folder)* |
| `Variance_Ratio_Tests.ipynb` | `Variance Ratio Tests Of Random Walk.pdf` |
| `Volatility_Cones.ipynb` | `Volatility_Cones_and_Their_Sampling_Properties.pdf` |

**Counts.** 14 PDFs · 15 notebooks · 1 data subfolder (`BTCUSDT_1m_*.parquet` caches).
