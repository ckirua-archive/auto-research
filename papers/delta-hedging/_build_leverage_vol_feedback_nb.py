#!/usr/bin/env python3
"""Generate Leverage_Effect_Volatility_Feedback_and_Self_Exciting_Market_Disruptions.ipynb."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

OUT = (
    Path(__file__).resolve().parent
    / "Leverage_Effect_Volatility_Feedback_and_Self_Exciting_Market_Disruptions.ipynb"
)


def cid() -> str:
    return uuid.uuid4().hex[:8]


def md(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "id": cid(),
        "metadata": {},
        "source": [line + "\n" for line in source.strip("\n").split("\n")],
    }


def code(source: str) -> dict:
    lines = source.strip("\n").split("\n")
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": cid(),
        "metadata": {},
        "outputs": [],
        "source": [ln + "\n" for ln in lines],
    }


cells: list[dict] = []

cells.append(
    md(
        r"""
# Leverage Effect, Volatility Feedback, and Self-Exciting Market Disruptions (Carr–Wu)

Practical research notebook for **Peter Carr & Liuren Wu**,
*Leverage Effect, Volatility Feedback, and Self-Exciting Market Disruptions*
(working paper; pdfTeX 2016), colocated as
`Leverage Effect Volatility Feedback and Self ExcitingMarket Disruptions.pdf`
under `papers/delta-hedging/`.

This is a **Rich Focus+Extract** of the paper's *implementable* channel —
the **three-source** equity-index dynamics $F_t=X_t A_t$ that separates
**(i) financial leverage** (power CEV / 3/2 variance $v^X$),
**(ii) volatility feedback** (correlated square-root $v^Z$, $\rho<0$), and
**(iii) self-exciting downside jumps** (intensity $v^J$ that jumps up when
price jumps down) — plus the **shock→IV skew / term-structure** response
patterns (Fig. 3 spirit) — **not** a full SPX OTC UKF re-estimation of
Tables 4–6 / Fig. 2–4, nor Compustat leverage panels for GE/WMT/JPM/DUK/XOM.

Empirics use **Binance USD-M Vision `trades`** (every fill; preferred over
`aggTrades`) via `papers/_utils` for **BTCUSDT**, plus optional **eapi**
European marks for live ATM IV / skew proxies. Crypto has **no corporate
balance sheet**, so "leverage" here is a **CEV / local-vol level-dependence
proxy** (plus futures gearing), not Merton distance-to-default.

### Paper claims (deepresearch)

1. **Three economic channels** (not one "leverage effect"). Equity index
   return–volatility negativity comes from:
   - **Financial leverage** — $F=X A$; $X^{-p}$ scales equity vol (Black 1976;
     active targeting à la Adrian–Shin 2010).
   - **Volatility feedback** — positive shocks to *systematic* asset risk raise
     cost of capital and cut $A$ ⇒ $\mathrm{corr}(dA,\mathrm{d}v^Z)=\rho<0$
     *even with fixed leverage* (Campbell–Hentschel; Bekaert–Wu).
   - **Self-exciting disruptions** — a large downside jump raises intensity of
     future downside jumps (Azizpour–Giesecke; Aït-Sahalia–Cacho-Diaz–Laeven).
2. **Asset dynamics (eqs. 2–4 / Q: 8–10).** Diffusion variance $v^Z$ (CIR) with
   $\rho<0$; negative jumps with Lévy density $\pi(x)=e^{-|x|/v_J}|x|^{-1}$
   and intensity $v^J$ that co-jumps *up* by $-\sigma_J x$ when $\ln A$ jumps
   by $x<0$.
3. **Leverage ratio (eq. 11 / Q: 12).**
   $dX/X=\delta X^{-p}\,dW$ under $\mathbb{Q}$ (independence of $W$ and asset
   Brownian). Drift under $\mathbb{P}$ targets $X$ on $(X,v^Z,v^J)$.
4. **3-factor SV rewrite (eqs. 14–15).** With $v^X=\delta^2 X^{-2p}$,
   $dv^X=\kappa_X(v^X)^2 dt-\sigma_X(v^X)^{3/2}dW$ (3/2 process;
   $\kappa_X=p(2p+1)$, $\sigma_X=2p$) + CIR $v^Z$ + self-exciting $v^J$.
5. **Disentangling via the IV surface (Fig. 3).**
   - $\tilde X$ / $v^X$ shocks → near-**parallel ATM term-structure** shift;
     ATM more than OTM (skew *flattens* when leverage rises).
   - $v^Z$ shocks → **short-maturity** level (fast $\kappa_Z$); skew softens as
     diffusion share rises.
   - $v^J$ shocks → **steeper negative skew** + **hump** (3–6m) term response.
6. **SPX estimates (Table 4 spirit).** $p\approx 3.49$, $\rho\approx -0.89$,
   $\kappa_Z\approx 3.01$, $\sigma_J\approx 5.65$, $\kappa_J\approx 0$; average
   vol contributions $\sim$ 10.7% / 16.0% / 13.0% from $(v^X,v^Z,v^J)$.
7. **Variance risk premium is multi-source.** Negative VRP comes mainly from
   diffusion-variance and jump-risk prices — **not** from leverage-induced
   variance (slightly *positive* premium in the paper).
8. **Capital-structure punchline.** Aggregate leverage **rises** with
   diffusion business risk ($\tilde\kappa_{XZ}>0$) but **falls** when
   self-exciting jump risk rises — options identify when markets delever.
9. **Cross-section.** Vol-feedback strongest for energy (systematic); leverage
   strongest for manufacturers (passive debt); banks mean-revert leverage
   (regulation). Index skew / return–vol corr more negative than single names
   (feedback + self-excitation via aggregation).

### Focus

Smoke-scale three-channel lab on BTCUSDT: Vision `trades` → 1m/5m path;
proxy return–$\Delta$RV and return–$\Delta$IV / skew correlations; detect
downside jumps and fit a **Hawkes** intensity bump; decompose RV into
continuous vs jump (MedRV); simulate Q-dynamics channel-by-channel and
show Fig.-3-style IV skew / term responses via BS-proxy Monte Carlo;
optional eapi ATM / 25Δ skew marks.

### Extract

> Equity index volatility variation and its interaction with the index return
> can come from three distinct channels. … Estimation shows that the volatility
> feedback effect reveals itself mainly in the variation of short-term options,
> the self-exciting behavior affects both short-term and long-term option
> variations, and the financial leverage variation has its largest impact on
> long-dated options.

### Paper ↔ notebook map

| Paper | Notebook |
|---|---|
| Eqs. (1)–(4), (8)–(12) $F=XA$ | Simulate / pathwise three channels |
| Eqs. (14)–(15) 3/2 + CIR + SE jumps | Discrete Euler–Maruyama smoke paths |
| Fig. 3 shock→IV responses | Channel-on/off IV skew & term MC |
| Table 2–3 return–IV / skew corr | BTC 5m RV + eapi ΔIV / skew proxies |
| Self-exciting $v^J$ (eq. 4/10) | Hawkes intensity after down jumps |
| Jump vs diffusion variance share | MedRV / bipower jump share |
| SPX UKF / Compustat / 5 names | **Proxy:** BTCUSDT trades + eapi |

### Practical subset & limitations

- No OTC SPX surface UKF; no Compustat $A_1$–$A_3$ / Merton DD.
- BTC "leverage" = CEV/local-vol level dependence, not book leverage.
- Smoke MC paths ≪ paper estimation sample; parameters are SPX-inspired
  defaults, not re-MLE'd on crypto.
- eapi marks are European-style snapshots for IV/skew levels, not a full
  maturity×strike panel for UKF filtering.
"""
    )
)

cells.append(
    code(
        r"""
from __future__ import annotations

import io
import math
import sys
import warnings
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image, display
from scipy.stats import norm

warnings.filterwarnings("ignore", category=RuntimeWarning)


def show_fig(fig=None) -> None:
    # Embed PNG even under MPLBACKEND=Agg / nbconvert.
    fig = fig or plt.gcf()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    display(Image(data=buf.getvalue()))


plt.rcParams.update(
    {
        "figure.figsize": (10, 4.5),
        "axes.grid": True,
        "grid.alpha": 0.3,
    }
)

NB_ROOT = Path.cwd().resolve()
for _ in range(6):
    if (NB_ROOT / "data").exists() and (NB_ROOT / "papers").exists():
        break
    if NB_ROOT.parent == NB_ROOT:
        break
    NB_ROOT = NB_ROOT.parent
DATA_DIR = NB_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
sys.path.insert(0, str(NB_ROOT / "papers"))

from _utils import load_or_download_trades  # noqa: E402

SYMBOL = "BTCUSDT"
LOOKBACK_DAYS = 1  # prefer Vision trades; keep smoke + cache light
ANNUALIZE = 365
RNG = np.random.default_rng(11)

# SPX-inspired Q-defaults (Table 4 spirit; smoke-scale, not re-estimated)
P_LEV = 1.5  # softer than SPX ~3.5 for numerical stability in smoke MC
RHO = -0.75
KAPPA_Z = 3.0
THETA_Z = 0.04
SIG_Z = 0.50
KAPPA_J = 0.05
THETA_J = 0.8
SIG_J = 4.0
V_J = 0.15  # mean |jump| scale under Q
N_PATHS = 400
N_STEPS = 48

PDF = (
    NB_ROOT
    / "papers"
    / "delta-hedging"
    / "Leverage Effect Volatility Feedback and Self ExcitingMarket Disruptions.pdf"
)

print(f"NB_ROOT={NB_ROOT}")
print(f"DATA_DIR={DATA_DIR} exists={DATA_DIR.exists()}")
print(f"PDF exists={PDF.exists()}: {PDF.name}")
print(
    f"{SYMBOL} | lookback={LOOKBACK_DAYS}d | prefer Vision trades | "
    f"MC paths={N_PATHS} | Carr–Wu 3-channel Focus+Extract"
)
"""
    )
)

cells.append(
    md(
        r"""
## 1. Data — Vision `trades` → 1m / 5m RV (+ optional eapi)

Prefer raw **`load_or_download_trades`**. Build 1-minute last-trade bars and a
5-minute realized-vol proxy. Optional **eapi** marks supply European ATM IV
and a 25Δ-put / 25Δ-call skew proxy for return–IV / return–skew correlations.
"""
    )
)

cells.append(
    code(
        r"""
def trades_to_1m(symbol: str, start: date, end: date) -> pd.Series:
    raw = load_or_download_trades(symbol, start, end, data_dir=DATA_DIR)
    raw = raw.copy()
    raw["time"] = pd.to_datetime(raw["time"], utc=True)
    px = "price" if "price" in raw.columns else raw.columns[1]
    s = (
        raw.set_index("time")[px]
        .astype(float)
        .resample("1min")
        .last()
        .dropna()
    )
    return s


end = date.today()
start = end - timedelta(days=LOOKBACK_DAYS)
cached = sorted(DATA_DIR.glob(f"{SYMBOL}_trades_*.parquet"))
if cached and LOOKBACK_DAYS <= 1:
    name = cached[-1].stem
    parts = name.split("_")
    if len(parts) >= 4:
        try:
            y0, y1 = parts[-2], parts[-1]
            start = date(int(y0[:4]), int(y0[4:6]), int(y0[6:8]))
            end = date(int(y1[:4]), int(y1[4:6]), int(y1[6:8]))
        except Exception:
            pass

px_1m = trades_to_1m(SYMBOL, start, end)
assert len(px_1m) > 30, "need trades→1m bars"
log_r_1m = np.log(px_1m).diff().dropna()
px_5m = px_1m.resample("5min").last().dropna()
log_r_5m = np.log(px_5m).diff().dropna()
sigma_5m = float(np.sqrt(ANNUALIZE * 24 * 12 * (log_r_5m**2).mean()))

print(
    f"{SYMBOL} trades→1m: {px_1m.index.min()} → {px_1m.index.max()} | "
    f"n={len(px_1m):,} | last={px_1m.iloc[-1]:,.4f}"
)
print(f"5m RV σ={sigma_5m:.2%}")

# Optional eapi marks
eapi_ok = False
eapi = None
sigma_imp = sigma_5m
sigma_imp_src = f"5m RV fallback σ={sigma_5m:.2%}"
r_use = 0.0
S_idx = float(px_1m.iloc[-1])
marks_path = DATA_DIR / "BTCUSDT_eapi_option_marks.parquet"
try:
    if marks_path.exists():
        em = pd.read_parquet(marks_path)
        eapi = em.copy()
        eapi["side"] = eapi["side"].astype(str).str.upper()
        for c in ("mark_iv", "delta", "T", "strike", "index_price", "rf"):
            if c in eapi.columns:
                eapi[c] = pd.to_numeric(eapi[c], errors="coerce")
        if "rf" in eapi.columns:
            eapi["rf"] = eapi["rf"].fillna(0.0)
        S_idx = float(eapi["index_price"].dropna().iloc[-1])
        mask = (
            (eapi["T"] > 7 / ANNUALIZE)
            & (eapi["T"] < 1.0)
            & eapi["mark_iv"].between(0.05, 2.0)
        )
        side_ok = (
            (eapi["side"].str.startswith("C") & eapi["delta"].between(0.05, 0.95))
            | (eapi["side"].str.startswith("P") & eapi["delta"].between(-0.95, -0.05))
        )
        eapi = eapi.loc[mask & side_ok].copy()
        eapi_ok = len(eapi) > 0
        if eapi_ok:
            calls = eapi[eapi["side"].str.startswith("C")].copy()
            calls["abs_m"] = (calls["delta"] - 0.5).abs()
            atm = calls.loc[calls["abs_m"].idxmin()]
            sigma_imp = float(atm["mark_iv"])
            r_use = float(atm["rf"]) if "rf" in atm.index and pd.notna(atm["rf"]) else 0.0
            sigma_imp_src = (
                f"eapi ATM T={float(atm['T']):.3f}y K={float(atm['strike']):,.0f}"
            )
            print(
                f"eapi marks: n={len(eapi):,} | index~{S_idx:,.2f} | "
                f"IV med={eapi['mark_iv'].median():.1%} | "
                f"T∈[{eapi['T'].min():.3f},{eapi['T'].max():.3f}]"
            )
            print(f"eapi ATM IV={sigma_imp:.2%} | {sigma_imp_src} | r={r_use:.4f}")
except Exception as exc:
    print(f"eapi optional skip: {exc}")

if not eapi_ok:
    print("eapi marks not used (cache missing or parse skip) — trades path still runs")

print(
    f"setup: S0_path={float(px_1m.iloc[-1]):,.2f} | σ_RV={sigma_5m:.2%} | "
    f"σ_imp={sigma_imp:.2%} ({sigma_imp_src})"
)
"""
    )
)

cells.append(
    md(
        r"""
## 2. Toolkit — BS IV, MedRV / BPV jump share, Hawkes intensity

Utilities for (i) BS call prices → numerical IV (shock–response section),
(ii) **MedRV / bipower** continuous-variance proxies and jump share, and
(iii) a simple **Hawkes** self-excitation intensity after tagged downside jumps.
"""
    )
)

cells.append(
    code(
        r"""
def bs_call(S, K, T, r, sigma, q=0.0):
    S, K, T, r, sigma, q = (np.asarray(x, dtype=float) for x in (S, K, T, r, sigma, q))
    T = np.maximum(T, 1e-12)
    sigma = np.maximum(sigma, 1e-12)
    disc_q = np.exp(-q * T)
    disc_r = np.exp(-r * T)
    vol = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma**2) * T) / vol
    d2 = d1 - vol
    return disc_q * S * norm.cdf(d1) - disc_r * K * norm.cdf(d2)


def bs_implied_vol(price, S, K, T, r=0.0, q=0.0, lo=1e-4, hi=5.0, n_bisect=60):
    # Scalar IV via bisection (robust for smoke MC).
    price = float(price)
    target = price
    # intrinsic under forwards
    fwd = S * math.exp((r - q) * T)
    intrinsic = max(math.exp(-r * T) * (fwd - K), 0.0)
    if target <= intrinsic + 1e-12:
        return lo
    a, b = lo, hi
    for _ in range(n_bisect):
        m = 0.5 * (a + b)
        pm = float(bs_call(S, K, T, r, m, q))
        if pm > target:
            b = m
        else:
            a = m
    return 0.5 * (a + b)


def medrv(returns: np.ndarray) -> float:
    # Andersen-Dobrev-Schaumburg MedRV (scaled to variance of the window).
    r = np.asarray(returns, dtype=float)
    if len(r) < 3:
        return float("nan")
    m = np.median(np.abs(np.column_stack([r[:-2], r[1:-1], r[2:]])), axis=1)
    # const ≈ π/(6-4√3+π) for MedRV
    const = math.pi / (6.0 - 4.0 * math.sqrt(3.0) + math.pi)
    return float(const * (math.pi / 6.0) * np.sum(m**2) * (len(r) / (len(r) - 2)))


def bipower_var(returns: np.ndarray) -> float:
    r = np.asarray(returns, dtype=float)
    if len(r) < 2:
        return float("nan")
    mu1 = math.sqrt(2.0 / math.pi)
    return float((1.0 / mu1**2) * np.sum(np.abs(r[1:]) * np.abs(r[:-1])))


def realized_var(returns: np.ndarray) -> float:
    r = np.asarray(returns, dtype=float)
    return float(np.sum(r**2))


def hawkes_intensity(
    event_times: np.ndarray,
    t_grid: np.ndarray,
    mu: float = 0.02,
    alpha: float = 0.8,
    beta: float = 4.0,
) -> np.ndarray:
    # Hawkes: lambda(t) = mu + sum alpha * exp(-beta*(t-ti)) for t>ti
    lam = np.full_like(t_grid, float(mu), dtype=float)
    if len(event_times) == 0:
        return lam
    for ti in event_times:
        dt = t_grid - ti
        mask = dt > 0
        lam[mask] += alpha * np.exp(-beta * dt[mask])
    return lam


# Rolling 30-bar MedRV / RV on 1m returns for path diagnostics
win = 30
rv_roll, med_roll, bp_roll = [], [], []
idx_roll = []
arr = log_r_1m.to_numpy()
for i in range(win, len(arr)):
    w = arr[i - win : i]
    rv_roll.append(realized_var(w))
    med_roll.append(medrv(w))
    bp_roll.append(bipower_var(w))
    idx_roll.append(log_r_1m.index[i])

roll = pd.DataFrame(
    {"RV": rv_roll, "MedRV": med_roll, "BPV": bp_roll}, index=pd.DatetimeIndex(idx_roll)
)
roll["jump_share"] = ((roll["RV"] - roll["MedRV"]).clip(lower=0) / roll["RV"]).replace(
    [np.inf, -np.inf], np.nan
)
print(
    f"rolling {win}-bar: mean jump_share={roll['jump_share'].mean():.2%} | "
    f"RV/MedRV={roll['RV'].mean():.3e}/{roll['MedRV'].mean():.3e}"
)
"""
    )
)

cells.append(
    md(
        r"""
## 3. Empirics — return–vol / return–skew channels on BTCUSDT

Paper Tables 2–3: strongly negative $\mathrm{corr}(r,\Delta\mathrm{IV})$; index
skew–return corr negative (self-excitation); single-name skew–return often
positive. Here we proxy with **5m RV innovations** and optional **eapi** ATM /
skew marks bucketed in calendar time.
"""
    )
)

cells.append(
    code(
        r"""
# --- Pathwise return vs ΔRV (vol-feedback / leverage proxy) ---
rv_5m = (log_r_5m**2).rename("rv")
# overlapping 12×5m ≈ 1h realized var, then Δ
rv_1h = rv_5m.rolling(12).sum()
ret_1h = np.log(px_5m).diff(12)
panel = pd.DataFrame({"ret": ret_1h, "drv": rv_1h.diff()}).dropna()
corr_ret_drv = float(panel["ret"].corr(panel["drv"]))
print(f"corr(1h ret, Δ1h-RV) = {corr_ret_drv:+.3f}  (paper SPX weekly ret–ΔIV ~ -0.8)")

# Tag large downside jumps on 5m returns
thr = 3.0 * float(log_r_5m.std())
down_jumps = log_r_5m[log_r_5m < -thr]
print(f"downside jumps (|r|>{thr:.4f}): n={len(down_jumps)}")

# Hawkes intensity on [0,1] day fraction
t0 = px_5m.index[0]
t_end = px_5m.index[-1]
span_sec = (t_end - t0).total_seconds()
event_t = np.array([(t - t0).total_seconds() / max(span_sec, 1.0) for t in down_jumps.index])
t_grid = np.linspace(0.0, 1.0, 200)
lam = hawkes_intensity(event_t, t_grid, mu=0.05, alpha=1.2, beta=8.0)

# Post-jump RV elevation: mean RV in next 6 bars after down jump vs unconditional
post = []
rv_series = log_r_5m**2
for ts in down_jumps.index:
    loc = rv_series.index.get_indexer([ts], method="pad")[0]
    if 0 <= loc < len(rv_series) - 6:
        post.append(float(rv_series.iloc[loc + 1 : loc + 7].mean()))
post_mean = float(np.mean(post)) if post else float("nan")
base_mean = float(rv_series.mean())
print(
    f"post-down-jump 30m RV mean={post_mean:.3e} vs unconditional={base_mean:.3e} | "
    f"ratio={post_mean / base_mean if base_mean > 0 else float('nan'):.2f}"
)

# --- Optional eapi: ATM IV + 25Δ skew vs recent path return ---
eapi_corr_iv = float("nan")
eapi_corr_skew = float("nan")
skew_proxy = float("nan")
atm_iv_level = float(sigma_imp)
if eapi_ok and eapi is not None and len(eapi):
    # nearest ~30d slice
    mid_T = eapi.loc[(eapi["T"] > 0.02) & (eapi["T"] < 0.25)].copy()
    if len(mid_T) >= 10:
        calls = mid_T[mid_T["side"].str.startswith("C")]
        puts = mid_T[mid_T["side"].str.startswith("P")]
        # ATM ~ |Δ|≈0.5 call
        if len(calls):
            c = calls.assign(ad=(calls["delta"] - 0.5).abs())
            atm_row = c.loc[c["ad"].idxmin()]
            atm_iv_level = float(atm_row["mark_iv"])
        # 25Δ put / 25Δ call
        p25 = puts.assign(ad=(puts["delta"] + 0.25).abs())
        c25 = calls.assign(ad=(calls["delta"] - 0.25).abs())
        if len(p25) and len(c25):
            iv_p = float(p25.loc[p25["ad"].idxmin(), "mark_iv"])
            iv_c = float(c25.loc[c25["ad"].idxmin(), "mark_iv"])
            # paper-style skew: (IV_25P - IV_25C) / ATM  (positive ⇒ neg RN skew)
            skew_proxy = (iv_p - iv_c) / max(atm_iv_level, 1e-8)
            print(
                f"eapi ~1m book: ATM IV={atm_iv_level:.2%} | "
                f"25Δ skew proxy=(IVp-IVc)/ATM={skew_proxy:+.3f}"
            )
    # Cross-section proxy: moneyness vs IV slope as "skew state"; correlate with
    # signed path return over lookback (single snapshot → use strike buckets)
    # Fallback: correlate 5m ret with lagged Δ of rolling RV as IV proxy already done.
    eapi_corr_iv = corr_ret_drv  # documented proxy when only one eapi snapshot
    eapi_corr_skew = float("nan")
    print(
        "note: single eapi snapshot → use path corr(ret,ΔRV) as return–vol channel; "
        "skew reported as cross-section level only"
    )

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].scatter(panel["ret"], panel["drv"], s=12, alpha=0.55, c="#1f4e79")
axes[0].axhline(0, color="k", lw=0.6)
axes[0].axvline(0, color="k", lw=0.6)
axes[0].set_xlabel("1h log return")
axes[0].set_ylabel("Δ (1h RV)")
axes[0].set_title(f"return–vol channel  corr={corr_ret_drv:+.2f}")

axes[1].plot(t_grid, lam, color="#b85c38", lw=1.6, label="Hawkes λ(t)")
if len(event_t):
    axes[1].vlines(event_t, 0, lam.max() * 1.05, colors="#888", alpha=0.35, lw=0.8)
axes[1].set_xlabel("day fraction")
axes[1].set_ylabel("intensity")
axes[1].set_title(f"self-excitation after down jumps (n={len(event_t)})")
axes[1].legend(loc="upper right", fontsize=8)
fig.suptitle("Carr–Wu channels on BTCUSDT Vision trades (smoke)", fontsize=11)
fig.tight_layout()
show_fig(fig)
"""
    )
)

cells.append(
    md(
        r"""
## 4. Simulate Q-dynamics — three channels (eqs. 14–15 / 8–10 spirit)

Euler–Maruyama smoke simulator for
$$
\frac{dF}{F}
=\sqrt{v^X}\,dW+\sqrt{v^Z}\,dZ+\int(e^x-1)(\mu-\nu)\,
,\qquad
dv^X=\kappa_X(v^X)^2 dt-\sigma_X(v^X)^{3/2}dW,
$$
with CIR $v^Z$ ($\rho=\mathrm{corr}(dZ,dZ^v)$) and self-exciting $v^J$.
We run **full**, **no-leverage** ($v^X$ frozen), **no-feedback** ($\rho=0$),
and **no-jumps** ($v^J\equiv0$) to isolate each channel's contribution to
terminal $\log F$ variance / skewness.
"""
    )
)

cells.append(
    code(
        r"""
def simulate_three_channel(
    n_paths: int,
    n_steps: int,
    T: float,
    S0: float,
    vX0: float,
    vZ0: float,
    vJ0: float,
    *,
    p: float = P_LEV,
    rho: float = RHO,
    kappa_z: float = KAPPA_Z,
    theta_z: float = THETA_Z,
    sig_z: float = SIG_Z,
    kappa_j: float = KAPPA_J,
    theta_j: float = THETA_J,
    sig_j: float = SIG_J,
    v_j: float = V_J,
    use_leverage: bool = True,
    use_feedback: bool = True,
    use_jumps: bool = True,
    rng: np.random.Generator = RNG,
) -> dict[str, np.ndarray]:
    # Return terminal log-return and pathwise mean states.
    dt = T / n_steps
    sqrt_dt = math.sqrt(dt)
    kappa_x = p * (2.0 * p + 1.0)
    sig_x = 2.0 * p
    rho_use = rho if use_feedback else 0.0

    logF = np.full(n_paths, math.log(S0))
    vX = np.full(n_paths, max(vX0, 1e-8))
    vZ = np.full(n_paths, max(vZ0, 1e-8))
    vJ = np.full(n_paths, max(vJ0, 1e-8))

    for _ in range(n_steps):
        z1 = rng.standard_normal(n_paths)
        z2 = rng.standard_normal(n_paths)
        z_v = rho_use * z1 + math.sqrt(max(1.0 - rho_use**2, 0.0)) * z2
        z_w = rng.standard_normal(n_paths)

        # jump: compound Poisson with intensity ≈ vJ * Λ, Λ=∫_{-∞}^0 π(x)dx truncated
        # use exponential negative jumps with mean size v_j, rate λ = vJ
        jump = np.zeros(n_paths)
        if use_jumps:
            lam = np.maximum(vJ, 0.0) * dt
            # Bernoulli approx for small λΔt
            occur = rng.random(n_paths) < (1.0 - np.exp(-lam))
            # size x ~ -Exp(1/v_j) truncated (negative)
            sizes = -rng.exponential(v_j, n_paths)
            jump = np.where(occur, sizes, 0.0)
            # self-excitation: ΔvJ = -σ_J * x * 1_{jump}  (x<0 ⇒ +)
            vJ = vJ + kappa_j * (theta_j - vJ) * dt - sig_j * jump
            vJ = np.maximum(vJ, 1e-8)
        else:
            vJ = vJ + kappa_j * (theta_j - vJ) * dt
            vJ = np.maximum(vJ, 1e-8)

        # diffusion variance CIR
        vZ_new = (
            vZ
            + kappa_z * (theta_z - vZ) * dt
            + sig_z * np.sqrt(np.maximum(vZ, 0.0)) * sqrt_dt * z_v
        )
        vZ = np.maximum(vZ_new, 1e-10)

        # leverage 3/2
        if use_leverage:
            vX_new = (
                vX
                + kappa_x * (vX**2) * dt
                - sig_x * (vX**1.5) * sqrt_dt * z_w
            )
            vX = np.clip(vX_new, 1e-10, 1.0)
            dW_term = np.sqrt(vX) * sqrt_dt * z_w
        else:
            dW_term = np.sqrt(vX0) * sqrt_dt * z_w

        dZ_term = np.sqrt(np.maximum(vZ, 0.0)) * sqrt_dt * z1
        # compensator for jumps: E[e^x-1] ≈ for Exp neg jumps: -v_j/(1+v_j)
        compensator = 0.0
        if use_jumps:
            compensator = (-v_j / (1.0 + v_j)) * np.maximum(vJ, 0.0) * dt
        logF = logF + dW_term + dZ_term + jump - 0.5 * (vX if use_leverage else vX0) * dt - 0.5 * vZ * dt - compensator

    ST = np.exp(logF)
    ret = logF - math.log(S0)
    return {
        "ST": ST,
        "log_ret": ret,
        "vX_T": vX,
        "vZ_T": vZ,
        "vJ_T": vJ,
    }


S0_lab = 100.0
T_lab = 1.0 / 12.0  # 1m horizon for smoke
vX0 = 0.02
vZ0 = float(theta_z := THETA_Z)
vJ0 = float(THETA_J)

configs = {
    "full": dict(use_leverage=True, use_feedback=True, use_jumps=True),
    "no_leverage": dict(use_leverage=False, use_feedback=True, use_jumps=True),
    "no_feedback": dict(use_leverage=True, use_feedback=False, use_jumps=True),
    "no_jumps": dict(use_leverage=True, use_feedback=True, use_jumps=False),
}

sim_stats = {}
for name, kw in configs.items():
    out = simulate_three_channel(
        N_PATHS, N_STEPS, T_lab, S0_lab, vX0, vZ0, vJ0, rng=np.random.default_rng(11), **kw
    )
    r = out["log_ret"]
    sim_stats[name] = {
        "var": float(np.var(r)),
        "std": float(np.std(r)),
        "skew": float(((r - r.mean()) ** 3).mean() / (np.std(r) ** 3 + 1e-16)),
        "p01": float(np.quantile(r, 0.01)),
        "mean_vJ_T": float(out["vJ_T"].mean()),
    }
    print(
        f"{name:12s}  var={sim_stats[name]['var']:.5f}  "
        f"skew={sim_stats[name]['skew']:+.3f}  "
        f"p01={sim_stats[name]['p01']:+.3f}  "
        f"E[vJ_T]={sim_stats[name]['mean_vJ_T']:.3f}"
    )

# variance share attribution (full vs ablated)
base_var = sim_stats["full"]["var"]
for name in ("no_leverage", "no_feedback", "no_jumps"):
    drop = base_var - sim_stats[name]["var"]
    print(f"Δvar(full − {name}) = {drop:+.5f}  ({100 * drop / base_var:+.1f}% of full)")
"""
    )
)

cells.append(
    md(
        r"""
## 5. Shock → IV skew / term structure (Fig. 3 spirit)

Hold two state variables at baseline and shock the third ($v^X$, $v^Z$, or
$v^J$). Price a European call strip by Monte Carlo under the Q-simulator,
invert to BS IV, and plot **moneyness skew** (short $T$) and **ATM term
structure** — the paper's qualitative fingerprints:

| Shock | Skew | Term structure |
|---|---|---|
| ↑ leverage ($v^X$) | ATM↑, skew flattens | near-parallel ATM lift |
| ↑ $v^Z$ | level↑, skew softens | short-end dominated |
| ↑ $v^J$ | **steeper** neg. skew | hump / longer persistence |
"""
    )
)

cells.append(
    code(
        r"""
def mc_call_price(ST: np.ndarray, K: float, r: float, T: float) -> float:
    payoff = np.maximum(ST - K, 0.0)
    return float(np.exp(-r * T) * payoff.mean())


def iv_surface_for_state(
    vX: float,
    vZ: float,
    vJ: float,
    *,
    strikes_rel: np.ndarray,
    mats: np.ndarray,
    n_paths: int = 250,
    n_steps: int = 32,
    S0: float = 100.0,
    r: float = 0.0,
    seed: int = 21,
) -> pd.DataFrame:
    rows = []
    for T in mats:
        out = simulate_three_channel(
            n_paths,
            max(8, int(n_steps * T / mats.min())),
            float(T),
            S0,
            vX,
            vZ,
            vJ,
            rng=np.random.default_rng(seed),
        )
        ST = out["ST"]
        for m in strikes_rel:
            K = S0 * float(m)
            px = mc_call_price(ST, K, r, float(T))
            try:
                iv = bs_implied_vol(px, S0, K, float(T), r=r)
            except Exception:
                iv = float("nan")
            rows.append({"T": float(T), "m": float(m), "K": K, "price": px, "iv": iv})
    return pd.DataFrame(rows)


strikes = np.array([0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15])
mats = np.array([1 / 12, 3 / 12, 6 / 12, 1.0])

base = dict(vX=0.02, vZ=0.04, vJ=0.8)
shocks = {
    "baseline": base,
    "vX_hi": {**base, "vX": 0.05},
    "vX_lo": {**base, "vX": 0.008},
    "vZ_hi": {**base, "vZ": 0.10},
    "vZ_lo": {**base, "vZ": 0.015},
    "vJ_hi": {**base, "vJ": 2.0},
    "vJ_lo": {**base, "vJ": 0.3},
}

surfaces = {}
for name, st in shocks.items():
    surfaces[name] = iv_surface_for_state(
        st["vX"], st["vZ"], st["vJ"], strikes_rel=strikes, mats=mats, n_paths=220, n_steps=28
    )
    atm = surfaces[name].loc[surfaces[name]["m"] == 1.0, "iv"]
    print(f"surface {name:8s}: ATM IV 1m→1y = "
          + " / ".join(f"{v:.1%}" for v in atm.to_numpy()))


def skew_1m(df: pd.DataFrame) -> pd.Series:
    s = df[np.isclose(df["T"], mats[0])].set_index("m")["iv"]
    return s


fig, axes = plt.subplots(2, 3, figsize=(12, 7.0), sharey="row")
# Row 0: 1m skew for each factor
for ax, factor, hi, lo, title in [
    (axes[0, 0], "vX", "vX_hi", "vX_lo", r"$v^X$ (leverage) shocks"),
    (axes[0, 1], "vZ", "vZ_hi", "vZ_lo", r"$v^Z$ (feedback) shocks"),
    (axes[0, 2], "vJ", "vJ_hi", "vJ_lo", r"$v^J$ (self-exciting) shocks"),
]:
    for lab, style, color in [
        ("baseline", "-", "#333333"),
        (hi, "--", "#1f4e79"),
        (lo, "-.", "#b85c38"),
    ]:
        s = skew_1m(surfaces[lab])
        ax.plot(s.index * 100, s.values * 100, style, color=color, lw=1.6, label=lab)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("relative strike %")
    ax.set_ylabel("1m IV %")
    ax.legend(fontsize=7, loc="best")

# Row 1: ATM term structure
for ax, hi, lo, title in [
    (axes[1, 0], "vX_hi", "vX_lo", r"ATM term — $v^X$"),
    (axes[1, 1], "vZ_hi", "vZ_lo", r"ATM term — $v^Z$"),
    (axes[1, 2], "vJ_hi", "vJ_lo", r"ATM term — $v^J$"),
]:
    for lab, style, color in [
        ("baseline", "-", "#333333"),
        (hi, "--", "#1f4e79"),
        (lo, "-.", "#b85c38"),
    ]:
        atm = surfaces[lab].loc[np.isclose(surfaces[lab]["m"], 1.0)].sort_values("T")
        ax.plot(atm["T"], atm["iv"] * 100, style, color=color, lw=1.6, label=lab)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("maturity (y)")
    ax.set_ylabel("ATM IV %")
    ax.legend(fontsize=7, loc="best")

fig.suptitle("Fig. 3 spirit — channel shocks → IV skew & term (MC smoke)", fontsize=11)
fig.tight_layout()
show_fig(fig)

# Quantitative fingerprints
def skew_metric(df: pd.DataFrame) -> float:
    # (IV_85 - IV_115) at 1m; positive => put wing rich / neg RN skew.
    s = skew_1m(df)
    return float(s.loc[0.85] - s.loc[1.15])


finger = {
    "skew_base": skew_metric(surfaces["baseline"]),
    "skew_vX_hi": skew_metric(surfaces["vX_hi"]),
    "skew_vZ_hi": skew_metric(surfaces["vZ_hi"]),
    "skew_vJ_hi": skew_metric(surfaces["vJ_hi"]),
    "atm1m_base": float(skew_1m(surfaces["baseline"]).loc[1.0]),
    "atm1m_vX_hi": float(skew_1m(surfaces["vX_hi"]).loc[1.0]),
    "atm1m_vZ_hi": float(skew_1m(surfaces["vZ_hi"]).loc[1.0]),
    "atm1m_vJ_hi": float(skew_1m(surfaces["vJ_hi"]).loc[1.0]),
}
print("skew(IV85-IV115) base/vX↑/vZ↑/vJ↑ = "
      f"{finger['skew_base']:+.3%} / {finger['skew_vX_hi']:+.3%} / "
      f"{finger['skew_vZ_hi']:+.3%} / {finger['skew_vJ_hi']:+.3%}")
print(
    "ATM 1m IV base/vX↑/vZ↑/vJ↑ = "
    f"{finger['atm1m_base']:.2%} / {finger['atm1m_vX_hi']:.2%} / "
    f"{finger['atm1m_vZ_hi']:.2%} / {finger['atm1m_vJ_hi']:.2%}"
)
"""
    )
)

cells.append(
    md(
        r"""
## 6. BTCUSDT path — local "leverage" CEV + discrete Δ vs eapi book

On the Vision `trades` 1m path, fit a crude **CEV** $\sigma(S)=\sigma_0(S/S_0)^{-\beta}$
elasticity (leverage-channel proxy), compare pathwise BS-Δ P&L of an ATM call
marked at $\sigma_{\mathrm{imp}}$, and report eapi book moneyness–IV slope as a
live skew snapshot.
"""
    )
)

cells.append(
    code(
        r"""
# CEV elasticity via OLS: log σ_local ~ const - β log(S/S0)
# local σ from absolute 5m returns / sqrt(dt)
dt_5m = 5.0 / (60.0 * 24.0 * ANNUALIZE)
abs_r = log_r_5m.abs()
sig_loc = abs_r / math.sqrt(dt_5m)
S_mid = px_5m.reindex(log_r_5m.index).ffill()
S0_path = float(S_mid.iloc[0])
x = np.log(np.maximum(S_mid / S0_path, 1e-12)).to_numpy()
y = np.log(np.maximum(sig_loc.to_numpy(), 1e-12))
mask = np.isfinite(x) & np.isfinite(y)
beta_hat = float(-np.polyfit(x[mask], y[mask], 1)[0])  # σ ∝ S^{-β}
print(f"CEV leverage proxy: β̂={beta_hat:.3f}  (paper SPX p~3.5; crypto β often milder)")

# Discrete delta-hedge P&L of short ATM call along 1m path
sigma_hedge = float(sigma_imp)
S_path = px_1m.to_numpy(dtype=float)
times = px_1m.index
T_opt = 30.0 / ANNUALIZE
K_atm = float(np.round(S_path[0] / 100.0) * 100.0)  # round to 100
if eapi_ok and eapi is not None and len(eapi):
    # prefer eapi ATM strike near spot
    calls = eapi[eapi["side"].str.startswith("C")].copy()
    if len(calls):
        calls["ad"] = (calls["delta"] - 0.5).abs()
        row = calls.loc[calls["ad"].idxmin()]
        K_atm = float(row["strike"])
        T_opt = float(row["T"])
        sigma_hedge = float(row["mark_iv"])


def bs_delta(S, K, T, r, sigma, q=0.0):
    if T <= 1e-12 or sigma <= 1e-12:
        return 1.0 if S > K else 0.0
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    return float(math.exp(-q * T) * norm.cdf(d1))


n = len(S_path)
t_rem = np.linspace(T_opt, max(T_opt * 0.5, T_opt - len(S_path) / (ANNUALIZE * 24 * 60)), n)
cash = 0.0
# short call + delta shares
delta0 = bs_delta(S_path[0], K_atm, t_rem[0], r_use, sigma_hedge)
shares = delta0
cash = float(bs_call(S_path[0], K_atm, t_rem[0], r_use, sigma_hedge)) - shares * S_path[0]
pnl_path = [0.0]
for i in range(1, n):
    # mark-to-market self-financing: shares fixed over bar, then rehedge
    cash = cash  # r≈0 intraday
    # rehedge
    d_new = bs_delta(S_path[i], K_atm, max(t_rem[i], 1e-6), r_use, sigma_hedge)
    cash -= (d_new - shares) * S_path[i]
    shares = d_new
    call_mtm = float(bs_call(S_path[i], K_atm, max(t_rem[i], 1e-6), r_use, sigma_hedge))
    pnl = cash + shares * S_path[i] - call_mtm  # short call hedge residual
    pnl_path.append(pnl)

pnl_path = np.asarray(pnl_path)
print(
    f"ATM hedge: K={K_atm:,.0f} T={T_opt:.3f}y σ={sigma_hedge:.2%} | "
    f"terminal hedge residual={pnl_path[-1]:+.2f} | "
    f"path σ(residual)={pnl_path.std():.2f}"
)

# eapi moneyness–IV slope
iv_slope = float("nan")
if eapi_ok and eapi is not None and len(eapi):
    book = eapi.copy()
    book["m"] = book["strike"] / S_idx
    book = book[(book["m"] > 0.8) & (book["m"] < 1.2) & (book["T"] > 0.03) & (book["T"] < 0.2)]
    if len(book) >= 8:
        coef = np.polyfit(book["m"].to_numpy(), book["mark_iv"].to_numpy(), 1)
        iv_slope = float(coef[0])
        print(f"eapi IV~a+b·(K/S): b={iv_slope:+.3f} (neg ⇒ put wing / skew)")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].plot(px_1m.index, S_path, color="#1f4e79", lw=1.0)
axes[0].set_title(f"{SYMBOL} 1m last (Vision trades)")
axes[0].set_ylabel("price")
axes[1].plot(px_1m.index, pnl_path, color="#b85c38", lw=1.0)
axes[1].axhline(0, color="k", lw=0.6)
axes[1].set_title("short ATM call — discrete BS-Δ residual")
axes[1].set_ylabel("P&L")
fig.tight_layout()
show_fig(fig)
"""
    )
)

cells.append(
    md(
        r"""
## 7. Focus+Extract summary
"""
    )
)

cells.append(
    code(
        r"""
summary = {
    "paper": "Carr–Wu — Leverage Effect, Volatility Feedback, Self-Exciting Disruptions Focus+Extract",
    "pdf": PDF.name,
    "pdf_exists": bool(PDF.exists()),
    "symbol": SYMBOL,
    "prefer": "Vision trades",
    "lookback_days": LOOKBACK_DAYS,
    "n_trades_1m": int(len(px_1m)),
    "sigma_5m_RV": float(sigma_5m),
    "sigma_imp": float(sigma_imp),
    "sigma_imp_src": sigma_imp_src,
    "eapi_ok": bool(eapi_ok),
    "corr_ret_dRV": float(corr_ret_drv),
    "n_down_jumps": int(len(down_jumps)),
    "post_jump_RV_ratio": float(post_mean / base_mean) if base_mean > 0 else float("nan"),
    "mean_jump_share_MedRV": float(roll["jump_share"].mean()),
    "CEV_beta_hat": float(beta_hat),
    "sim_full_var": float(sim_stats["full"]["var"]),
    "sim_full_skew": float(sim_stats["full"]["skew"]),
    "sim_no_jumps_skew": float(sim_stats["no_jumps"]["skew"]),
    "skew_metric_base": float(finger["skew_base"]),
    "skew_metric_vJ_hi": float(finger["skew_vJ_hi"]),
    "atm1m_vZ_hi": float(finger["atm1m_vZ_hi"]),
    "atm1m_vX_hi": float(finger["atm1m_vX_hi"]),
    "hedge_residual": float(pnl_path[-1]),
    "eapi_skew_proxy": float(skew_proxy) if skew_proxy == skew_proxy else None,
    "eapi_iv_slope": float(iv_slope) if iv_slope == iv_slope else None,
    "mc_paths": N_PATHS,
    "data_gap": (
        "SPX OTC UKF + Compustat A1–A3 / 5-name panel → BTCUSDT Vision trades 1d "
        "+ eapi Europeans; CEV β proxy for leverage; smoke MC paths "
        f"{N_PATHS}≪ estimation sample; no re-MLE of (p,ρ,σ_J)"
    ),
}

print("=== Carr–Wu Focus+Extract summary ===")
for k, v in summary.items():
    print(f"  {k}: {v}")

print(
    f"\nFocus+Extract: corr(ret,ΔRV)={summary['corr_ret_dRV']:+.2f}; "
    f"post-jump RV×{summary['post_jump_RV_ratio']:.2f}; "
    f"MedRV jump share={summary['mean_jump_share_MedRV']:.1%}; "
    f"CEV β̂={summary['CEV_beta_hat']:.2f}; "
    f"sim skew full/no-jumps={summary['sim_full_skew']:+.2f}/{summary['sim_no_jumps_skew']:+.2f}; "
    f"IV skew base→vJ↑={summary['skew_metric_base']:+.2%}→{summary['skew_metric_vJ_hi']:+.2%}; "
    f"σ={summary['sigma_imp']:.2%} ({summary['sigma_imp_src']})."
)
print("Done — Carr–Wu Leverage / Vol-Feedback / Self-Exciting Focus+Extract smoke complete.")
"""
    )
)

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "cells": cells,
}

OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print(f"wrote {OUT} ({len(cells)} cells)")
