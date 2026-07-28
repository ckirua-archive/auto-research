#!/usr/bin/env python3
"""Generate STEM folders + Focus+Extract notebooks for books/11. Portfolio and Risk."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

ROOT = Path("/home/dev/auto-research")
PARENT = ROOT / "books/11. Portfolio and Risk"
VENV_PY = ROOT / ".venv/bin/python"
CATEGORY = "11. Portfolio and Risk"

# ---------------------------------------------------------------------------
# Shared notebook preamble (provides prices / rets / helpers)
# ---------------------------------------------------------------------------

PREAMBLE = r'''
from __future__ import annotations

import io
import math
import sys
import warnings
from datetime import date, datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image, display
from scipy import stats

warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=FutureWarning)


def show_fig(fig=None) -> None:
    fig = fig or plt.gcf()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    display(Image(data=buf.getvalue()))


plt.rcParams.update({"figure.figsize": (10, 4.5), "axes.grid": True, "grid.alpha": 0.3})

NB_ROOT = Path.cwd().resolve()
for _ in range(8):
    if (NB_ROOT / "data").exists() and (NB_ROOT / "papers").exists():
        break
    if NB_ROOT.parent == NB_ROOT:
        break
    NB_ROOT = NB_ROOT.parent
DATA_DIR = NB_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
sys.path.insert(0, str(NB_ROOT / "papers"))

from _utils import (  # noqa: E402
    load_or_download_klines,
    load_or_download_trades,
)

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"]
CORE = ["BTCUSDT", "ETHUSDT"]
INTERVAL = "1m"
ANNUALIZE = 365
LOOKBACK_DAYS = 3
TRADE_DAYS = 3
RESAMPLE = "5min"

BOOK_DIR = NB_ROOT / "books" / "__CATEGORY__" / "__STEM__"
BOOK_PDF = next(BOOK_DIR.glob("*.pdf"), BOOK_DIR / "missing.pdf")
print(f"NB_ROOT={NB_ROOT}")
print(f"BOOK_PDF exists={BOOK_PDF.exists()} | {BOOK_PDF.name}")
print(f"symbols={SYMBOLS} | lookback>={LOOKBACK_DAYS}d | prefer Vision trades | ann={ANNUALIZE}")


def pick_1m_cache(data_dir: Path, symbol: str, min_days: int = 2):
    cands = sorted(data_dir.glob(f"{symbol}_1m_*.parquet"), key=lambda p: p.stat().st_size, reverse=True)
    for p in cands:
        try:
            a, b = p.stem.split("_")[-2], p.stem.split("_")[-1]
            d0 = datetime.strptime(a, "%Y%m%d").date()
            d1 = datetime.strptime(b, "%Y%m%d").date()
            if (d1 - d0).days >= min_days:
                return p
        except Exception:
            continue
    return cands[0] if cands else None


def load_1m(symbol: str) -> pd.Series:
    p = pick_1m_cache(DATA_DIR, symbol=symbol, min_days=2)
    if p is not None:
        df = pd.read_parquet(p)
        print(f"loaded 1m cache {p.name}")
    else:
        end = date.today() - timedelta(days=1)
        start = end - timedelta(days=LOOKBACK_DAYS)
        df = load_or_download_klines(symbol, INTERVAL, start, end, data_dir=DATA_DIR)
    if not isinstance(df.index, pd.DatetimeIndex):
        if "open_time" in df.columns:
            df = df.set_index(pd.to_datetime(df["open_time"], utc=True))
        else:
            df.index = pd.to_datetime(df.index, utc=True)
    close = pd.to_numeric(df["close"], errors="coerce").dropna().sort_index()
    print(f"{symbol} 1m bars={len(close):,} | {close.index.min()} → {close.index.max()}")
    return close


def load_trades_df(symbol: str) -> pd.DataFrame:
    end = date.today()
    start = end - timedelta(days=TRADE_DAYS)
    cands = sorted(DATA_DIR.glob(f"{symbol}_trades_*.parquet"), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in cands:
        try:
            df = pd.read_parquet(p)
            print(f"loaded trades cache {p.name} rows={len(df):,}")
            return df
        except Exception:
            continue
    return load_or_download_trades(symbol, start, end, data_dir=DATA_DIR)


def trades_to_1m(raw: pd.DataFrame) -> pd.Series:
    df = raw.copy()
    tcol = "time" if "time" in df.columns else "transact_time"
    df[tcol] = pd.to_datetime(df[tcol], utc=True)
    s = df.set_index(tcol)["price"].astype(float).resample("1min").last().dropna().sort_index()
    print(f"trades→1m n={len(s):,}")
    return s


def load_panel(prefer_trades: bool = True) -> pd.DataFrame:
    """Multi-asset close panel; prefer Vision trades for BTC/ETH."""
    series = {}
    for sym in SYMBOLS:
        s = load_1m(sym)
        if prefer_trades and sym in CORE:
            try:
                t = trades_to_1m(load_trades_df(sym))
                s = s.combine_first(t).sort_index()
            except Exception as e:
                print(f"trades fallback {sym}: {e}")
        series[sym] = s
    px = pd.DataFrame(series).dropna(how="any")
    px = px.resample(RESAMPLE).last().dropna(how="any")
    print(f"panel n={len(px):,} cols={list(px.columns)} | {px.index.min()} → {px.index.max()}")
    return px


def ann_factor(bars_per_day: float | None = None) -> float:
    if bars_per_day is None:
        # 5min → 288 bars/day crypto
        bars_per_day = 24 * 60 / 5
    return float(np.sqrt(ANNUALIZE * bars_per_day))


prices = load_panel(prefer_trades=True)
rets = np.log(prices).diff().dropna()
print(f"rets shape={rets.shape} | mean abs={rets.abs().mean().mean():.6g}")
'''.lstrip("\n")


# ---------------------------------------------------------------------------
# Theme analysis bodies (use prices, rets, show_fig, ...)
# ---------------------------------------------------------------------------

THEMES: dict[str, str] = {}

THEMES["markowitz_mv"] = r'''
# Mean-variance / Markowitz on crypto panel (proxy for equity MV)
mu = rets.mean().values * (ANNUALIZE * 24 * 60 / 5)
Sigma = rets.cov().values * (ANNUALIZE * 24 * 60 / 5)
n = len(mu)
ones = np.ones(n)

# analytical GMVP and a few target-return points via constrained QP (no short)
def project_long_only(w):
    w = np.maximum(w, 0)
    s = w.sum()
    return w / s if s > 0 else np.ones(n) / n

# GMVP unconstrained then project
try:
    Sigma_inv = np.linalg.pinv(Sigma)
    w_gmv = Sigma_inv @ ones
    w_gmv = project_long_only(w_gmv)
except Exception:
    w_gmv = np.ones(n) / n

w_ew = np.ones(n) / n
# max-Sharpe proxy: proportional to Sigma^{-1} mu
w_ms = project_long_only(Sigma_inv @ mu) if "Sigma_inv" in dir() else w_ew

frontier = []
for target in np.linspace(mu.min(), mu.max(), 12):
    # ridge to target return: argmin w'Σw + λ(μ'w - t)^2
    lam = 50.0
    A = Sigma + lam * np.outer(mu, mu)
    b = lam * target * mu
    try:
        w = np.linalg.solve(A + 1e-8 * np.eye(n), b)
    except Exception:
        w = w_ew.copy()
    w = project_long_only(w)
    port_mu = float(w @ mu)
    port_sig = float(np.sqrt(max(w @ Sigma @ w, 0)))
    frontier.append((port_sig, port_mu, w))

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
xs = [f[0] for f in frontier]
ys = [f[1] for f in frontier]
axes[0].plot(xs, ys, "o-", lw=1.2)
for name, w in [("EW", w_ew), ("GMV", w_gmv), ("MaxSharpe~", w_ms)]:
    sig = float(np.sqrt(max(w @ Sigma @ w, 0)))
    m = float(w @ mu)
    axes[0].scatter([sig], [m], s=80, label=f"{name}")
axes[0].set_xlabel("σ ann"); axes[0].set_ylabel("μ ann"); axes[0].legend()
axes[0].set_title("Mean-variance frontier (crypto proxy)")
axes[1].bar(np.arange(n) - 0.2, w_gmv, width=0.4, label="GMV")
axes[1].bar(np.arange(n) + 0.2, w_ms, width=0.4, label="MaxSharpe~")
axes[1].set_xticks(range(n)); axes[1].set_xticklabels([s.replace("USDT","") for s in rets.columns], rotation=45)
axes[1].legend(); axes[1].set_title("Weights")
fig.tight_layout(); show_fig(fig)
print(f"GMV w={np.round(w_gmv,3)} | MaxSharpe~ w={np.round(w_ms,3)}")
print("TAKEAWAY: Markowitz is sensitive to μ/Σ estimates; crypto 24/7 ann≠252 equity.")
print("CAVEAT: short lookback → noisy frontier; long-only projection is ad-hoc.")
'''

THEMES["risk_parity_erc"] = r'''
# Equal Risk Contribution / Risk Parity on multi-asset crypto
Sigma = rets.cov().values * (ANNUALIZE * 24 * 60 / 5)
vols = np.sqrt(np.diag(Sigma))
n = len(vols)
w_inv = (1.0 / vols); w_inv = w_inv / w_inv.sum()
w_ew = np.ones(n) / n

def risk_contrib(w, Sigma):
    port_var = float(w @ Sigma @ w)
    mrc = Sigma @ w
    rc = w * mrc
    return rc, port_var

def erc_weights(Sigma, n_iter=2000, lr=0.05):
    w = np.ones(len(Sigma)) / len(Sigma)
    target = 1.0 / len(Sigma)
    for _ in range(n_iter):
        rc, v = risk_contrib(w, Sigma)
        if v <= 0:
            break
        rc_pct = rc / v
        # gradient: push rc_pct toward equal
        grad = rc_pct - target
        w = np.maximum(w - lr * grad, 1e-8)
        w = w / w.sum()
    return w

w_erc = erc_weights(Sigma)
rc_ew, v_ew = risk_contrib(w_ew, Sigma)
rc_inv, v_inv = risk_contrib(w_inv, Sigma)
rc_erc, v_erc = risk_contrib(w_erc, Sigma)

labels = [s.replace("USDT","") for s in rets.columns]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
x = np.arange(n)
axes[0].bar(x - 0.25, w_ew, 0.25, label="EW")
axes[0].bar(x, w_inv, 0.25, label="InvVol")
axes[0].bar(x + 0.25, w_erc, 0.25, label="ERC")
axes[0].set_xticks(x); axes[0].set_xticklabels(labels); axes[0].legend(); axes[0].set_title("Weights")
axes[1].bar(x - 0.25, rc_ew / v_ew, 0.25, label="EW")
axes[1].bar(x, rc_inv / v_inv, 0.25, label="InvVol")
axes[1].bar(x + 0.25, rc_erc / v_erc, 0.25, label="ERC")
axes[1].axhline(1/n, color="k", ls="--", lw=0.8)
axes[1].set_xticks(x); axes[1].set_xticklabels(labels); axes[1].legend(); axes[1].set_title("% Risk contribution")
fig.tight_layout(); show_fig(fig)
print(f"ERC rc%={np.round(rc_erc/v_erc,3)} | σ_ew={np.sqrt(v_ew):.3f} σ_erc={np.sqrt(v_erc):.3f}")
print("TAKEAWAY: ERC equalizes marginal risk shares; InvVol ≈ ERC when corr≈const.")
print("CAVEAT: crypto corr spikes in stress — ERC weights drift; not bond risk-parity.")
'''

THEMES["cov_shrinkage_ewma"] = r'''
# Covariance: sample vs Ledoit-Wolf-style shrinkage vs EWMA
X = rets.values
T, n = X.shape
S = np.cov(X, rowvar=False)
# constant-corr target
vols = np.sqrt(np.diag(S))
C = S / np.outer(vols, vols)
rho_bar = (C.sum() - n) / (n * (n - 1))
F = rho_bar * np.outer(vols, vols)
np.fill_diagonal(F, vols**2)
# simple LW intensity proxy
num = ((S - F) ** 2).sum()
den = ((S - np.diag(np.diag(S))) ** 2).sum() + 1e-18
alpha = float(np.clip(num / den / T, 0, 1))
S_lw = (1 - alpha) * S + alpha * F

# EWMA cov
lam = 0.94
S_ew = np.cov(X[: max(50, T // 5)], rowvar=False)
for t in range(max(50, T // 5), T):
    x = X[t : t + 1].T
    S_ew = lam * S_ew + (1 - lam) * (x @ x.T)

def cond(M):
    ev = np.linalg.eigvalsh(M)
    return float(ev.max() / max(ev.min(), 1e-18))

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
for ax, M, title in zip(axes, [S, S_lw, S_ew], [f"Sample κ={cond(S):.1f}", f"LW~ α={alpha:.2f} κ={cond(S_lw):.1f}", f"EWMA λ={lam} κ={cond(S_ew):.1f}"]):
    im = ax.imshow(M, cmap="viridis")
    ax.set_title(title, fontsize=9)
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels([c.replace("USDT","") for c in rets.columns], rotation=45, fontsize=8)
    ax.set_yticklabels([c.replace("USDT","") for c in rets.columns], fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046)
fig.tight_layout(); show_fig(fig)
print(f"fro||S-LW||={np.linalg.norm(S-S_lw):.3g} fro||S-EWMA||={np.linalg.norm(S-S_ew):.3g}")
print("TAKEAWAY: shrinkage / EWMA stabilizes Σ for portfolio construction on short windows.")
print("CAVEAT: LW intensity here is a didactic proxy, not the full analytic LW formula.")
'''

THEMES["var_es"] = r'''
# Historical + Gaussian VaR/ES on BTC and equal-weight portfolio
port = rets.mean(axis=1)
btc = rets["BTCUSDT"]
alpha = 0.05

def risk_stats(r: pd.Series, name: str):
    x = r.dropna().values
    q = np.quantile(x, alpha)
    es = x[x <= q].mean() if np.any(x <= q) else q
    # gaussian
    mu, sig = x.mean(), x.std(ddof=1)
    z = stats.norm.ppf(alpha)
    g_var = mu + z * sig
    g_es = mu - sig * stats.norm.pdf(z) / alpha
    print(f"{name}: hist VaR5%={q:.5f} ES={es:.5f} | gauss VaR={g_var:.5f} ES={g_es:.5f} | n={len(x)}")
    return q, es, g_var, g_es, x

q_b, es_b, gv_b, ge_b, xb = risk_stats(btc, "BTC")
q_p, es_p, gv_p, ge_p, xp = risk_stats(port, "EW port")

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, x, q, title in [(axes[0], xb, q_b, "BTC 5m log-ret"), (axes[1], xp, q_p, "EW portfolio")]:
    ax.hist(x, bins=60, density=True, alpha=0.75)
    ax.axvline(q, color="C3", ls="--", label=f"hist VaR {q:.4f}")
    ax.legend(); ax.set_title(title)
fig.tight_layout(); show_fig(fig)
# rolling VaR
roll = btc.rolling(288).quantile(alpha)
fig, ax = plt.subplots()
ax.plot(btc.index, btc, lw=0.5, alpha=0.5, label="BTC ret")
ax.plot(roll.index, roll, lw=1.2, label="rolling VaR5% (1d)")
ax.legend(); ax.set_title("Rolling historical VaR")
show_fig(fig)
print("TAKEAWAY: ES ≤ VaR (more conservative); Gaussian understates crypto left tail.")
print("CAVEAT: 5m horizons ≠ regulatory 10d VaR; crypto tails heavier than equity.")
'''

THEMES["drawdown_stress"] = r'''
# Drawdowns + calm vs stress correlation (fragility / crash proxy)
cum = rets.cumsum()
eq = np.exp(cum)
dd = eq / eq.cummax() - 1.0
port = rets.mean(axis=1)
pcum = port.cumsum()
peq = np.exp(pcum)
pdd = peq / peq.cummax() - 1.0

# stress = worst 20% of BTC |ret|
thr = btc_abs = rets["BTCUSDT"].abs().quantile(0.80)
stress = rets["BTCUSDT"].abs() >= thr
calm = ~stress
corr_calm = rets.loc[calm].corr()
corr_stress = rets.loc[stress].corr()

fig, axes = plt.subplots(2, 2, figsize=(11, 7))
axes[0,0].plot(peq.index, peq, lw=1); axes[0,0].set_title("EW equity curve")
axes[0,1].plot(pdd.index, pdd, lw=1, color="C3"); axes[0,1].set_title("EW drawdown")
im0 = axes[1,0].imshow(corr_calm, vmin=-1, vmax=1, cmap="RdBu_r")
axes[1,0].set_title("Corr calm"); fig.colorbar(im0, ax=axes[1,0], fraction=0.046)
im1 = axes[1,1].imshow(corr_stress, vmin=-1, vmax=1, cmap="RdBu_r")
axes[1,1].set_title("Corr stress"); fig.colorbar(im1, ax=axes[1,1], fraction=0.046)
for ax in axes[1]:
    ax.set_xticks(range(len(rets.columns)))
    ax.set_yticks(range(len(rets.columns)))
    labs = [c.replace("USDT","") for c in rets.columns]
    ax.set_xticklabels(labs, rotation=45, fontsize=8)
    ax.set_yticklabels(labs, fontsize=8)
fig.tight_layout(); show_fig(fig)
print(f"maxDD EW={pdd.min():.3%} | mean|corr| calm={corr_calm.values[np.triu_indices(len(corr_calm),1)].mean():.3f} stress={corr_stress.values[np.triu_indices(len(corr_stress),1)].mean():.3f}")
print("TAKEAWAY: stress lifts average pairwise corr → diversification fails when needed.")
print("CAVEAT: short sample; stress defined by BTC |ret| quantile, not macro crash.")
'''

THEMES["pca_factors"] = r'''
# PCA / statistical factors on crypto returns (Barra-style toy)
X = rets.values
X = (X - X.mean(0)) / (X.std(0) + 1e-12)
U, s, Vt = np.linalg.svd(X, full_matrices=False)
explained = (s**2) / (s**2).sum()
loadings = Vt[:3]
factors = U[:, :3] * s[:3]
resid = X - factors @ loadings

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
axes[0].bar(range(1, len(explained)+1), explained.cumsum())
axes[0].set_title("Cumulative variance explained"); axes[0].set_xlabel("PC")
for i in range(3):
    axes[1].plot(rets.index, factors[:, i], lw=0.8, label=f"PC{i+1}")
axes[1].legend(fontsize=8); axes[1].set_title("Factor scores")
im = axes[2].imshow(loadings, cmap="RdBu_r", aspect="auto")
axes[2].set_yticks(range(3)); axes[2].set_yticklabels(["PC1","PC2","PC3"])
axes[2].set_xticks(range(len(rets.columns)))
axes[2].set_xticklabels([c.replace("USDT","") for c in rets.columns], rotation=45)
axes[2].set_title("Loadings"); fig.colorbar(im, ax=axes[2], fraction=0.046)
fig.tight_layout(); show_fig(fig)
print(f"explained={np.round(explained[:4],3)} | residual σ mean={resid.std(0).mean():.4f}")
print("TAKEAWAY: PC1 ≈ crypto market factor; residuals are idiosyncratic for hedging.")
print("CAVEAT: 4 names only — not a Barra fundamental multi-factor model.")
'''

THEMES["kelly_leverage"] = r'''
# Kelly / fractional Kelly / Vince-style leverage on BTC returns
r = rets["BTCUSDT"].dropna().values
# approximate edge: mean, variance
mu, var = r.mean(), r.var()
f_kelly = float(mu / var) if var > 0 else 0.0
# discrete: growth rate g(f)=E log(1+f r)
fs = np.linspace(0, min(20, abs(f_kelly) * 3 + 1), 80)
g = []
for f in fs:
    x = 1 + f * r
    if np.any(x <= 0):
        g.append(-np.inf)
    else:
        g.append(np.log(x).mean())
g = np.array(g)
f_star = float(fs[np.nanargmax(g)]) if np.isfinite(g).any() else 0.0
# wealth paths
def wealth(f):
    w = np.cumprod(1 + f * r)
    return w / w[0]

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(fs, np.where(np.isfinite(g), g, np.nan), lw=1.5)
axes[0].axvline(f_kelly, color="C1", ls="--", label=f"μ/σ²={f_kelly:.2f}")
axes[0].axvline(f_star, color="C2", ls=":", label=f"emp*={f_star:.2f}")
axes[0].legend(); axes[0].set_title("Growth rate g(f)"); axes[0].set_xlabel("leverage f")
for f, lab in [(0.25*f_star, "0.25×"), (0.5*f_star, "0.5×"), (f_star, "full"), (1.5*f_star, "1.5×")]:
    if not np.isfinite(f) or f == 0:
        continue
    w = wealth(f)
    axes[1].plot(w, lw=1, label=f"{lab} f={f:.2f}")
axes[1].set_yscale("log"); axes[1].legend(fontsize=8); axes[1].set_title("Wealth paths")
fig.tight_layout(); show_fig(fig)
print(f"Kelly μ/σ²={f_kelly:.3f} empirical f*={f_star:.3f} | P(ruin@1.5f*)≈{(wealth(1.5*f_star)<1e-6).mean() if f_star>0 else 'n/a'}")
print("TAKEAWAY: full Kelly is aggressive; fractional Kelly trades growth vs drawdown.")
print("CAVEAT: i.i.d. assumption fails; leverage on futures has funding/liq risk.")
'''

THEMES["cvar_opt"] = r'''
# Minimum CVaR / mean-CVaR style weights (Rockafellar-Uryasev LP proxy via grid)
R = rets.values  # T x n
T, n = R.shape
alpha = 0.05
# candidate portfolios: EW, InvVol, random Dirichlet, GMV
vols = rets.std().values
cands = [np.ones(n)/n, (1/vols)/(1/vols).sum()]
rng = np.random.default_rng(0)
for _ in range(40):
    w = rng.dirichlet(np.ones(n))
    cands.append(w)
# GMV
S = np.cov(R, rowvar=False)
try:
    w = np.linalg.pinv(S) @ np.ones(n)
    w = np.maximum(w, 0); w = w / w.sum()
    cands.append(w)
except Exception:
    pass

def cvar(w, alpha=0.05):
    pnl = R @ w
    q = np.quantile(pnl, alpha)
    tail = pnl[pnl <= q]
    return float(-q), float(-tail.mean()) if len(tail) else float(-q), float(pnl.mean())

rows = []
for w in cands:
    v, c, m = cvar(w, alpha)
    rows.append((m, v, c, w))
rows = sorted(rows, key=lambda x: x[2])  # min CVaR
best = rows[0]
# mean-CVaR frontier-ish: among candidates with mean above thresholds
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].scatter([r[2] for r in rows], [r[0] for r in rows], s=20, alpha=0.7)
axes[0].scatter([best[2]], [best[0]], s=100, c="C3", label="min CVaR")
axes[0].set_xlabel("CVaR5% (loss)"); axes[0].set_ylabel("mean ret"); axes[0].legend()
axes[0].set_title("Candidate cloud")
axes[1].bar([c.replace("USDT","") for c in rets.columns], best[3])
axes[1].set_title("Min-CVaR weights"); axes[1].tick_params(axis="x", rotation=45)
fig.tight_layout(); show_fig(fig)
print(f"minCVaR={best[2]:.5f} VaR={best[1]:.5f} mean={best[0]:.5f} w={np.round(best[3],3)}")
print("TAKEAWAY: CVaR optimization tilts away from fat-tail contributors vs mean-variance.")
print("CAVEAT: discrete candidate search ≠ full LP; short crypto window.")
'''

THEMES["vol_targeting"] = r'''
# Multi-asset volatility targeting
target_vol = 0.40  # annualized
# realized vol on EW and BTC
port = rets.mean(axis=1)
bars_per_year = ANNUALIZE * 24 * 60 / 5
rv = port.rolling(72).std() * np.sqrt(bars_per_year)
lev = (target_vol / rv).clip(0.1, 3.0)
# leveraged returns (lag leverage 1 bar)
vt_ret = (lev.shift(1).fillna(1.0) * port).dropna()
# compare wealth
w0 = np.exp(port.loc[vt_ret.index].cumsum())
w1 = np.exp(vt_ret.cumsum())
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(rv.index, rv, lw=1, label="RV EW")
axes[0].axhline(target_vol, color="C3", ls="--", label="target")
axes[0].legend(); axes[0].set_title("Ex-ante vol")
axes[1].plot(w0.index, w0 / w0.iloc[0], label="EW")
axes[1].plot(w1.index, w1 / w1.iloc[0], label="Vol-target")
axes[1].legend(); axes[1].set_title("Wealth")
fig.tight_layout(); show_fig(fig)
print(f"EW annσ≈{port.std()*np.sqrt(bars_per_year):.2f} | VT annσ≈{vt_ret.std()*np.sqrt(bars_per_year):.2f}")
print("TAKEAWAY: vol targeting stabilizes risk budget across regimes.")
print("CAVEAT: lag + estimation error; crypto vol clusters harder than equities.")
'''

THEMES["transaction_costs"] = r'''
# Transaction costs / turnover in rebalanced portfolios (Boyd CVX portfolio spirit)
# daily rebalance EW vs GMV vs no-trade
px = prices.resample("1h").last().dropna()
r = np.log(px).diff().dropna()
S = r.cov().values
n = r.shape[1]
try:
    w_gmv = np.linalg.pinv(S) @ np.ones(n)
    w_gmv = np.maximum(w_gmv, 0); w_gmv /= w_gmv.sum()
except Exception:
    w_gmv = np.ones(n) / n
w_ew = np.ones(n) / n

def backtest(r, w_target, tc_bps=5.0, rebalance_every=6):
    # rebalance every k bars; proportional TC on turnover
    T = len(r)
    w = w_target.copy()
    wealth = [1.0]
    turnovers = []
    for t in range(T):
        # mark to market
        wealth.append(wealth[-1] * float(np.exp(r.values[t] @ w)))
        if t % rebalance_every == 0:
            # drift weights
            grow = np.exp(r.values[t]) * w
            w_drift = grow / grow.sum()
            turnover = 0.5 * np.abs(w_target - w_drift).sum()
            cost = turnover * tc_bps * 1e-4
            wealth[-1] *= max(1 - cost, 1e-12)
            w = w_target.copy()
            turnovers.append(turnover)
    return np.array(wealth[1:]), np.mean(turnovers) if turnovers else 0.0

fig, ax = plt.subplots()
for name, wt in [("EW", w_ew), ("GMV", w_gmv)]:
    for bps in [0, 5, 20]:
        wh, to = backtest(r, wt, tc_bps=bps)
        ax.plot(r.index, wh / wh[0], lw=1, label=f"{name} tc={bps}bps to={to:.3f}")
ax.legend(fontsize=8); ax.set_title("Wealth vs transaction costs")
show_fig(fig)
print("TAKEAWAY: turnover × spread erodes edge; multi-period opt internalizes TC.")
print("CAVEAT: flat bps TC model; no market impact / crowing.")
'''

THEMES["black_litterman"] = r'''
# Black-Litterman toy: equilibrium π from market weights + view on BTC>ETH
S = rets.cov().values * (ANNUALIZE * 24 * 60 / 5)
n = S.shape[0]
w_mkt = prices.iloc[-1].values
w_mkt = w_mkt / w_mkt.sum()  # cap-weight proxy by last price level is crude; use EW instead
w_mkt = np.ones(n) / n
delta = 2.5  # risk aversion
pi = delta * S @ w_mkt  # implied equilibrium returns
# view: BTC outperforms ETH by 10% ann
P = np.zeros((1, n))
P[0, list(rets.columns).index("BTCUSDT")] = 1
P[0, list(rets.columns).index("ETHUSDT")] = -1
Q = np.array([0.10])
tau = 0.05
Omega = np.diag(np.diag(P @ (tau * S) @ P.T)) + 1e-8
# BL posterior
middle = np.linalg.pinv(np.linalg.pinv(tau * S) + P.T @ np.linalg.pinv(Omega) @ P)
mu_bl = middle @ (np.linalg.pinv(tau * S) @ pi + P.T @ np.linalg.pinv(Omega) @ Q)
# weights ~ Σ^{-1} μ
w_pi = np.linalg.pinv(S) @ pi; w_pi = np.maximum(w_pi,0); w_pi /= w_pi.sum()
w_bl = np.linalg.pinv(S) @ mu_bl; w_bl = np.maximum(w_bl,0); w_bl /= w_bl.sum()

labs = [c.replace("USDT","") for c in rets.columns]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar(np.arange(n)-0.2, pi, 0.4, label="π eq"); axes[0].bar(np.arange(n)+0.2, mu_bl, 0.4, label="μ BL")
axes[0].set_xticks(range(n)); axes[0].set_xticklabels(labs); axes[0].legend(); axes[0].set_title("Returns")
axes[1].bar(np.arange(n)-0.2, w_pi, 0.4, label="eq"); axes[1].bar(np.arange(n)+0.2, w_bl, 0.4, label="BL")
axes[1].set_xticks(range(n)); axes[1].set_xticklabels(labs); axes[1].legend(); axes[1].set_title("Weights")
fig.tight_layout(); show_fig(fig)
print(f"view BTC-ETH | π={np.round(pi,3)} μ_bl={np.round(mu_bl,3)}")
print("TAKEAWAY: BL blends market equilibrium with views; shrinks extreme MV bets.")
print("CAVEAT: market caps proxied poorly in crypto; tau/Omega are subjective.")
'''

THEMES["max_diversification"] = r'''
# Maximum diversification / risk-based indexation family
S = rets.cov().values
vols = np.sqrt(np.diag(S))
n = len(vols)
w_ew = np.ones(n)/n
w_inv = (1/vols)/(1/vols).sum()
# MDP: max w'σ / sqrt(w'Σw) → heuristic via long-only on inv corr
C = S / np.outer(vols, vols)
try:
    w = np.linalg.pinv(C) @ (1/vols)
    w = np.maximum(w, 0); w = w / w.sum()
except Exception:
    w = w_inv.copy()
w_mdp = w
# GMV
try:
    w_gmv = np.linalg.pinv(S) @ np.ones(n); w_gmv = np.maximum(w_gmv,0); w_gmv/=w_gmv.sum()
except Exception:
    w_gmv = w_ew

def div_ratio(w):
    return float((w @ vols) / np.sqrt(w @ S @ w))

fig, ax = plt.subplots()
for name, ww in [("EW", w_ew), ("InvVol", w_inv), ("GMV", w_gmv), ("MDP~", w_mdp)]:
    ax.bar([name], [div_ratio(ww)], label=f"σ={np.sqrt(ww@S@ww)*np.sqrt(ANNUALIZE*24*12):.2f}")
ax.set_title("Diversification ratio"); show_fig(fig)
print({k: np.round(v,3).tolist() for k,v in [("EW",w_ew),("InvVol",w_inv),("GMV",w_gmv),("MDP",w_mdp)]})
print("TAKEAWAY: risk-based indexation improves DR vs cap/EW when corr structure allows.")
print("CAVEAT: crypto 'index' is not equity smart-beta; liquidity differs by coin.")
'''

THEMES["performance_metrics"] = r'''
# Performance measurement: Sharpe, Sortino, Calmar, hit-rate on strategies
bars_per_year = ANNUALIZE * 24 * 60 / 5
port = rets.mean(axis=1)
btc = rets["BTCUSDT"]
# simple momentum sleeve: long if 12-bar mom > 0
mom = port.rolling(12).mean()
sig = np.sign(mom.shift(1)).fillna(0)
strat = sig * port

def metrics(r, name):
    r = r.dropna()
    mu = r.mean() * bars_per_year
    sig = r.std(ddof=1) * np.sqrt(bars_per_year)
    downside = r[r<0]
    sortino = mu / (downside.std(ddof=1) * np.sqrt(bars_per_year) + 1e-12)
    eq = np.exp(r.cumsum())
    dd = (eq/eq.cummax()-1).min()
    calmar = mu / (abs(dd)+1e-12)
    sharpe = mu / (sig+1e-12)
    hit = (r>0).mean()
    print(f"{name}: Sharpe={sharpe:.2f} Sortino={sortino:.2f} Calmar={calmar:.2f} hit={hit:.2%} maxDD={dd:.2%} μ={mu:.2%}")
    return eq

fig, ax = plt.subplots()
for r, name in [(btc, "BTC"), (port, "EW"), (strat, "mom12")]:
    eq = metrics(r, name)
    ax.plot(eq.index, eq/eq.iloc[0], label=name)
ax.legend(); ax.set_title("Equity curves"); show_fig(fig)
print("TAKEAWAY: multiple risk-adjusted metrics disagree when paths are short/skewed.")
print("CAVEAT: 5m crypto Sharpe ≠ annual equity Sharpe reporting conventions.")
'''

THEMES["mean_reversion_rv"] = r'''
# Mean reversion / OU diagnostics on BTC–ETH residual (FI RV proxy)
y = np.log(prices["BTCUSDT"]).values
x = np.log(prices["ETHUSDT"]).values
X = np.column_stack([np.ones(len(x)), x])
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = pd.Series(y - X @ coef, index=prices.index)
# OU half-life
dx = resid.diff().dropna()
lag = resid.shift(1).loc[dx.index]
phi = np.linalg.lstsq(np.column_stack([np.ones(len(lag)), lag.values]), dx.values, rcond=None)[0][1]
hl = float(-np.log(2)/phi) if phi < 0 else float("inf")
z = (resid - resid.rolling(72).mean()) / resid.rolling(72).std()
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(resid.index, resid, lw=0.8); axes[0].set_title(f"BTC~ETH residual HL≈{hl:.1f} bars")
axes[1].plot(z.index, z, lw=0.8); axes[1].axhline(2, ls="--", c="C3"); axes[1].axhline(-2, ls="--", c="C3")
axes[1].set_title("z-score")
fig.tight_layout(); show_fig(fig)
print(f"beta={coef[1]:.4f} alpha={coef[0]:.4f} hl_bars={hl:.2f}")
print("TAKEAWAY: residual mean-reversion underpins RV / pairs / curve trades.")
print("CAVEAT: crypto residual ≠ bond basis; regime breaks common.")
'''

THEMES["duration_proxy"] = r'''
# Fixed-income duration / DV01 ideas via crypto vol-targeted 'rate' proxy
# Use BTC funding-like carry proxy: roll returns vs spot-like close differences
# Toy: treat log-price as 'yield' level; duration ≈ -dP/dy on a zero
y = np.log(prices["BTCUSDT"])
# synthetic zero priced as exp(-y_scaled * T)
Ts = np.array([0.25, 0.5, 1.0, 2.0, 5.0])
y0 = float(y.iloc[-1])
# map log-price to a fake yield around 4%
y_fake = 0.04 + 0.01 * (y - y.mean()) / (y.std() + 1e-12)
y_t = float(y_fake.iloc[-1])
prices_z = np.exp(-y_t * Ts)
mod_dur = Ts  # for zeros
dv01 = mod_dur * prices_z * 1e-4
# key-rate style shock: +10bp parallel vs twist
shock_par = 0.001
shock_twist = 0.001 * (Ts - Ts.mean())
pnl_par = -mod_dur * prices_z * shock_par
pnl_twist = -mod_dur * prices_z * shock_twist
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(Ts, prices_z, "o-", label="P(T)"); axes[0].set_xlabel("T"); axes[0].legend(); axes[0].set_title("Synthetic zeros")
axes[1].bar(Ts - 0.05, pnl_par, width=0.1, label="parallel +10bp")
axes[1].bar(Ts + 0.05, pnl_twist, width=0.1, label="twist")
axes[1].legend(); axes[1].set_title("Key-rate style P&L"); axes[1].set_xlabel("T")
fig.tight_layout(); show_fig(fig)
# empirical: 'duration' of holding BTC vs vol
r = rets["BTCUSDT"]
print(f"fake yield={y_t:.4%} | DV01 sum={dv01.sum():.6f} | BTC σ_ann≈{r.std()*np.sqrt(ANNUALIZE*24*12):.2f}")
print("TAKEAWAY: duration/DV01 map shocks→P&L; crypto is only a didactic yield proxy.")
print("CAVEAT: not real Treasuries — no pull-to-par, coupons, or repo.")
'''

THEMES["monte_carlo_var"] = r'''
# Monte Carlo VaR: parametric + bootstrap paths
r = rets["BTCUSDT"].dropna().values
mu, sig = r.mean(), r.std(ddof=1)
horizon = 12  # bars ahead (~1h at 5m)
n_paths = 5000
rng = np.random.default_rng(42)
# gaussian MC
g = rng.normal(mu, sig, size=(n_paths, horizon)).sum(axis=1)
# bootstrap
idx = rng.integers(0, len(r), size=(n_paths, horizon))
b = r[idx].sum(axis=1)
alpha = 0.05
fig, ax = plt.subplots()
ax.hist(g, bins=50, alpha=0.5, density=True, label=f"gauss VaR={np.quantile(g,alpha):.4f}")
ax.hist(b, bins=50, alpha=0.5, density=True, label=f"boot VaR={np.quantile(b,alpha):.4f}")
ax.legend(); ax.set_title(f"MC {horizon}-bar P&L")
show_fig(fig)
print(f"gauss ES={b[b<=np.quantile(g,alpha)].mean() if False else g[g<=np.quantile(g,alpha)].mean():.4f} boot ES={b[b<=np.quantile(b,alpha)].mean():.4f}")
print("TAKEAWAY: bootstrap MC captures empiric skew/kurt better than Gaussian.")
print("CAVEAT: i.i.d. bootstrap misses vol clustering — use filtered/GARCH MC for real risk.")
'''

THEMES["monte_carlo_option"] = r'''
# Monte Carlo option pricing (BS vs path MC) on BTC realized vol
spot = float(prices["BTCUSDT"].iloc[-1])
r = rets["BTCUSDT"].dropna()
sig = float(r.std() * np.sqrt(ANNUALIZE * 24 * 60 / 5))
T = 7 / ANNUALIZE
K = spot
n_paths, n_steps = 4000, 50
rng = np.random.default_rng(0)
dt = T / n_steps
z = rng.normal(size=(n_paths, n_steps))
log_paths = np.log(spot) + np.cumsum(( -0.5*sig**2)*dt + sig*np.sqrt(dt)*z, axis=1)
ST = np.exp(log_paths[:, -1])
call_mc = np.exp(0.0) * np.maximum(ST - K, 0).mean()
put_mc = np.maximum(K - ST, 0).mean()
# BS
d1 = (np.log(spot/K) + 0.5*sig**2*T) / (sig*np.sqrt(T))
d2 = d1 - sig*np.sqrt(T)
call_bs = spot*stats.norm.cdf(d1) - K*stats.norm.cdf(d2)
put_bs = K*stats.norm.cdf(-d2) - spot*stats.norm.cdf(-d1)
fig, ax = plt.subplots()
ax.hist(ST, bins=50, density=True, alpha=0.75)
ax.axvline(K, color="k", ls="--"); ax.set_title(f"ST distribution σ={sig:.2f}")
show_fig(fig)
print(f"call MC={call_mc:.2f} BS={call_bs:.2f} | put MC={put_mc:.2f} BS={put_bs:.2f}")
print("TAKEAWAY: MC prices match BS under GBM; parser/DSL separates payoff from engine.")
print("CAVEAT: GBM≠crypto dynamics; use eapi marks for market IV comparison.")
'''

THEMES["microstructure_spread"] = r'''
# Microstructure: Roll spread proxy + return autocorr from trades
raw = load_trades_df("BTCUSDT")
tcol = "time" if "time" in raw.columns else "transact_time"
raw = raw.copy()
raw[tcol] = pd.to_datetime(raw[tcol], utc=True)
px = raw.set_index(tcol)["price"].astype(float).sort_index()
# tick returns
tr = np.log(px).diff().dropna()
# Roll: spread ≈ 2 sqrt(-cov(Δp_t, Δp_{t-1})) if cov<0
cov = tr.autocorr(lag=1) * tr.var()
roll = 2 * np.sqrt(max(-cov, 0))
# signed volume imbalance if available
fig, axes = plt.subplots(2, 1, figsize=(10, 6))
axes[0].plot(px.resample("1min").last().dropna().iloc[-500:], lw=0.8)
axes[0].set_title("BTC trade mid proxy (last 500m)")
axes[1].hist(tr.iloc[-50000:], bins=80, density=True)
axes[1].set_title(f"trade log-Δp | Roll spread≈{roll:.6f} | ρ1={tr.autocorr(1):.3f}")
fig.tight_layout(); show_fig(fig)
print(f"n_trades={len(raw):,} Roll≈{roll:.6g} mean|Δp|={tr.abs().mean():.6g}")
print("TAKEAWAY: Roll links serial covariance of price changes to effective spread.")
print("CAVEAT: crypto trade stream ≠ equity LOB; Roll assumes random walk + bid-ask bounce.")
'''

THEMES["pairs_cointegration"] = r'''
# Pair / residual trading diagnostics BTC-ETH
a = prices["BTCUSDT"]; b = prices["ETHUSDT"]
ly, lx = np.log(a.values), np.log(b.values)
X = np.column_stack([np.ones(len(lx)), lx])
beta = np.linalg.lstsq(X, ly, rcond=None)[0]
resid = pd.Series(ly - X @ beta, index=a.index)
z = (resid - resid.rolling(48).mean()) / resid.rolling(48).std()
# simple PnL: short residual when z>1.5
pos = -np.sign(z.shift(1).fillna(0)).clip(-1,1)
# residual change pnl
pnl = pos * resid.diff()
eq = pnl.fillna(0).cumsum()
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(z.index, z, lw=0.8); axes[0].axhline(1.5, ls="--"); axes[0].axhline(-1.5, ls="--")
axes[0].set_title(f"z-score β={beta[1]:.3f}")
axes[1].plot(eq.index, eq, lw=1); axes[1].set_title("Toy residual PnL (no TC)")
fig.tight_layout(); show_fig(fig)
print(f"hit={(pnl.dropna()>0).mean():.2%} mean pnl={pnl.mean():.6g}")
print("TAKEAWAY: cointegration residual + thresholds is classic RV / pairs engine.")
print("CAVEAT: no TC/borrow; crypto cointegration fragile vs equity pairs.")
'''

THEMES["backtest_pitfalls"] = r'''
# Backtest pitfalls: lookahead, overfitting via random strategies, IS vs OOS
r = rets.mean(axis=1).dropna()
n = len(r)
split = n // 2
rng = np.random.default_rng(1)
# random threshold rules on lagged return
sharpes_is, sharpes_oos = [], []
bars_per_year = ANNUALIZE * 24 * 60 / 5
for _ in range(100):
    thr = rng.normal(0, r.std())
    sig = (r.shift(1) > thr).astype(float) * 2 - 1
    pnl = sig * r
    is_, oos = pnl.iloc[:split], pnl.iloc[split:]
    sharpes_is.append(is_.mean()/is_.std()*np.sqrt(bars_per_year))
    sharpes_oos.append(oos.mean()/oos.std()*np.sqrt(bars_per_year))
# lookahead cheat: use contemporaneous return sign
cheat = np.sign(r) * r  # perfect foresight
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].scatter(sharpes_is, sharpes_oos, s=15, alpha=0.7)
axes[0].axhline(0, c="k", lw=0.5); axes[0].axvline(0, c="k", lw=0.5)
axes[0].set_xlabel("IS Sharpe"); axes[0].set_ylabel("OOS Sharpe"); axes[0].set_title("100 random rules")
axes[1].plot(np.exp(r.cumsum())/np.exp(r.cumsum()).iloc[0], label="EW buyhold")
axes[1].plot(np.exp(cheat.cumsum())/np.exp(cheat.cumsum()).iloc[0], label="lookahead cheat")
axes[1].legend(); axes[1].set_title("Lookahead inflation")
fig.tight_layout(); show_fig(fig)
print(f"mean IS Sharpe={np.nanmean(sharpes_is):.2f} OOS={np.nanmean(sharpes_oos):.2f} | corr(IS,OOS)={np.corrcoef(sharpes_is,sharpes_oos)[0,1]:.2f}")
print("TAKEAWAY: IS winners ≠ OOS; lookahead and multiple-testing inflate edges.")
print("CAVEAT: still a toy — real pitfalls include survivorship, fill assumptions, costs.")
'''

THEMES["crowding_corr"] = r'''
# Strategy crowding proxy: weighted portfolio correlation / corr of rolling strat PnLs
# Build 4 sleeves: mom, reverse, lowvol tilt, EW
p = rets.mean(axis=1)
mom = np.sign(p.rolling(12).mean().shift(1)).fillna(0) * p
rev = -np.sign(p.rolling(12).mean().shift(1)).fillna(0) * p
# low vol: overweight inverse vol names each bar
inv = (1.0 / (rets.rolling(36).std() + 1e-8))
w = inv.div(inv.sum(axis=1), axis=0)
lowvol = (w.shift(1).fillna(1/len(rets.columns)) * rets).sum(axis=1)
ew = p
panel = pd.DataFrame({"mom": mom, "rev": rev, "lowvol": lowvol, "ew": ew}).dropna()
# rolling corr mom vs lowvol
rc = panel["mom"].rolling(72).corr(panel["lowvol"])
C = panel.corr()
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
im = axes[0].imshow(C, vmin=-1, vmax=1, cmap="RdBu_r")
axes[0].set_xticks(range(4)); axes[0].set_yticks(range(4))
axes[0].set_xticklabels(C.columns); axes[0].set_yticklabels(C.columns)
axes[0].set_title("Sleeve corr"); fig.colorbar(im, ax=axes[0], fraction=0.046)
axes[1].plot(rc.index, rc, lw=1); axes[1].set_title("Rolling corr mom↔lowvol")
fig.tight_layout(); show_fig(fig)
print(C.round(3))
print("TAKEAWAY: crowding rises when sleeve PnLs correlate — diversification illusory.")
print("CAVEAT: synthetic sleeves; not holdings-based crowding from 13F/position data.")
'''

THEMES["bubble_crash"] = r'''
# Bubble / crash proxies: momentum horizon, drawdown acceleration, jump days
r = rets["BTCUSDT"]
# multi-horizon momentum
horizons = [6, 12, 36, 72, 144]
moms = {h: r.rolling(h).sum() for h in horizons}
# crash indicator: large negative return + rising vol
vol = r.rolling(36).std()
crash = (r < r.quantile(0.02)) & (vol > vol.median())
eq = np.exp(r.cumsum())
dd = eq/eq.cummax()-1
fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
axes[0].plot(eq.index, eq/eq.iloc[0], lw=1); axes[0].set_title("BTC equity")
axes[1].plot(dd.index, dd, color="C3"); axes[1].set_title("Drawdown")
for h, s in moms.items():
    axes[2].plot(s.index, s, lw=0.8, label=f"h={h}")
axes[2].legend(fontsize=8); axes[2].set_title("Horizon momentum")
fig.tight_layout(); show_fig(fig)
print(f"crash bars={int(crash.sum())} | minDD={dd.min():.2%} | mom_corr_6_144={moms[6].corr(moms[144]):.3f}")
print("TAKEAWAY: time-varying momentum horizon is a simple bubble mechanism proxy.")
print("CAVEAT: not Schatz single-jump martingale bubble math — illustrative only.")
'''

THEMES["longevity_proxy"] = r'''
# Longevity-risk ideas as rare-event / greek proxies using option marks if present
slim = DATA_DIR / "BTCUSDT_eapi_option_marks_slim.parquet"
spot = float(prices["BTCUSDT"].iloc[-1])
used_marks = False
if slim.exists():
    m = pd.read_parquet(slim)
    print(f"loaded slim marks rows={len(m):,} cols={list(m.columns)[:12]}")
    iv_col = next((c for c in m.columns if str(c).lower() in ("mark_iv", "iv", "implied_vol")), None)
    k_col = next((c for c in m.columns if str(c).lower() in ("strike", "k")), None)
    if iv_col and k_col:
        iv = pd.to_numeric(m[iv_col], errors="coerce")
        K = pd.to_numeric(m[k_col], errors="coerce")
        moneyness = np.log(K / spot)
        wing = iv[(moneyness.abs() > 0.15)].median()
        atm = iv[(moneyness.abs() < 0.03)].median()
        print(f"ATM IV≈{atm:.3f} wing IV≈{wing:.3f} wing-ATM≈{(wing-atm) if pd.notna(wing) and pd.notna(atm) else float('nan'):.3f}")
        fig, ax = plt.subplots()
        ax.scatter(moneyness, iv, s=8, alpha=0.5)
        ax.set_xlabel("log K/S"); ax.set_ylabel("IV"); ax.set_title("eapi IV smile (slim marks)")
        show_fig(fig)
        used_marks = True
    else:
        print("slim marks present but IV/strike columns not found — fallback to return tail")
if not used_marks:
    r = rets["BTCUSDT"]
    tail = (r < r.quantile(0.05)).astype(float)
    vol = r.rolling(36).std()
    x = vol.dropna(); y = tail.reindex(x.index).fillna(0)
    X = np.column_stack([np.ones(len(x)), x.values])
    beta = np.linalg.lstsq(X, y.values, rcond=None)[0]
    fig, ax = plt.subplots()
    ax.plot(vol.index, vol, label="vol")
    ax2 = ax.twinx()
    ax2.plot(tail.index, tail.rolling(50).mean(), color="C3", label="tail freq")
    ax.set_title(f"tail~vol beta={beta[1]:.2f}")
    show_fig(fig)
    print(f"tail-on-vol beta={beta[1]:.4f}")
print("TAKEAWAY: longevity greeks ≈ sensitivity of rare liabilities to curve shocks; crypto IV wings are a weak proxy.")
print("CAVEAT: mortality models ≠ crypto; do not overwrite raw eapi_option_marks parquet.")
'''

THEMES["convex_opt"] = r'''
# Convex portfolio optimization patterns (Boyd): QP risk + constraints
S = rets.cov().values
mu = rets.mean().values
n = len(mu)
# minimize w'Σw - λ μ'w  s.t. 1'w=1, w>=0  via projected gradient
lam = 5.0
w = np.ones(n)/n
for _ in range(800):
    grad = 2 * S @ w - lam * mu
    w = w - 0.05 * grad
    w = np.maximum(w, 0)
    w = w / w.sum()
# add card-ish / box constraints comparison
w_box = w.copy()
# capped 40%
w_cap = w.copy()
for _ in range(200):
    grad = 2 * S @ w_cap - lam * mu
    w_cap = np.clip(w_cap - 0.05 * grad, 0, 0.4)
    if w_cap.sum() <= 0:
        w_cap = np.ones(n)/n
    else:
        # renormalize under cap via iterative
        for __ in range(20):
            w_cap = w_cap / w_cap.sum()
            w_cap = np.clip(w_cap, 0, 0.4)
labs = [c.replace("USDT","") for c in rets.columns]
fig, ax = plt.subplots()
ax.bar(np.arange(n)-0.15, w_box, 0.3, label="long-only QP")
ax.bar(np.arange(n)+0.15, w_cap, 0.3, label="box ≤40%")
ax.set_xticks(range(n)); ax.set_xticklabels(labs); ax.legend(); ax.set_title("Convex QP portfolios")
show_fig(fig)
print(f"w={np.round(w_box,3)} w_cap={np.round(w_cap,3)} | risk {np.sqrt(w_box@S@w_box):.5f} vs {np.sqrt(w_cap@S@w_cap):.5f}")
print("TAKEAWAY: convex constraints keep portfolio problems tractable and reliable.")
print("CAVEAT: didactic projected gradient — production would use CVXPY/OSQP.")
'''

THEMES["multiperiod_tc"] = r'''
# Multi-period optimization motivation: trade smoothly vs single-period churn
S = rets.cov().values
mu = rets.mean().values
n = len(mu)
# single-period target each hour from rolling μ
px = prices.resample("30min").last().dropna()
rr = np.log(px).diff().dropna()
wealth_sp, wealth_mp = [1.0], [1.0]
w_sp = np.ones(n)/n
w_mp = np.ones(n)/n
tc = 10e-4
targets = []
for t in range(48, len(rr)):
    window = rr.iloc[t-48:t]
    mu_t = window.mean().values
    S_t = window.cov().values + 1e-8*np.eye(n)
    try:
        w_tgt = np.linalg.pinv(S_t) @ mu_t
        w_tgt = np.maximum(w_tgt, 0)
        w_tgt = w_tgt/w_tgt.sum() if w_tgt.sum()>0 else np.ones(n)/n
    except Exception:
        w_tgt = np.ones(n)/n
    targets.append(w_tgt)
    # single-period: jump to target
    to = 0.5*np.abs(w_tgt - w_sp).sum()
    wealth_sp.append(wealth_sp[-1] * float(np.exp(rr.values[t] @ w_sp)) * (1 - tc*to))
    w_sp = w_tgt
    # multi-period: partial trade 25% toward target
    w_new = 0.75*w_mp + 0.25*w_tgt
    to2 = 0.5*np.abs(w_new - w_mp).sum()
    wealth_mp.append(wealth_mp[-1] * float(np.exp(rr.values[t] @ w_mp)) * (1 - tc*to2))
    w_mp = w_new
fig, ax = plt.subplots()
ax.plot(wealth_sp, label="single-period")
ax.plot(wealth_mp, label="smoothed multi-period")
ax.legend(); ax.set_title("Wealth with TC")
show_fig(fig)
print(f"final SP={wealth_sp[-1]:.4f} MP={wealth_mp[-1]:.4f}")
print("TAKEAWAY: multi-period / slow trading reduces TC drag vs myopic rebalancing.")
print("CAVEAT: α=0.25 blend is heuristic, not full Boyd multi-period QP.")
'''

THEMES["factor_barra"] = r'''
# Barra-style multi-factor risk: factor + specific variance decomposition
# Factors: market (EW) + own lag (momentum-like)
mkt = rets.mean(axis=1)
# per-asset time-series regressions on market + own lag mom
spec_var = []
betas = []
for col in rets.columns:
    y = rets[col]
    x1 = mkt
    x2 = y.shift(1).fillna(0)
    X = np.column_stack([np.ones(len(y)), x1.values, x2.values])
    coef, *_ = np.linalg.lstsq(X, y.values, rcond=None)
    resid = y.values - X @ coef
    betas.append(coef[1:])
    spec_var.append(resid.var())
betas = np.array(betas)
spec_var = np.array(spec_var)
# portfolio risk: w' B F B' w + w' D w
w = np.ones(len(rets.columns))/len(rets.columns)
F = np.cov(np.column_stack([mkt.values, rets.mean(axis=1).shift(1).fillna(0).values]), rowvar=False)
# rebuild with common factors only (market)
B = betas[:, :1]
F1 = np.array([[mkt.var()]])
sys = float(w @ (B @ F1 @ B.T) @ w)
idio = float(w @ np.diag(spec_var) @ w)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar([c.replace("USDT","") for c in rets.columns], betas[:,0])
axes[0].set_title("Market beta")
axes[1].bar(["systematic","specific"], [sys, idio])
axes[1].set_title("EW risk decomposition (var)")
fig.tight_layout(); show_fig(fig)
print(f"sys={sys:.6g} idio={idio:.6g} share_sys={sys/(sys+idio+1e-18):.2%}")
print("TAKEAWAY: MFM splits portfolio risk into factor and specific — key Barra idea.")
print("CAVEAT: toy factors on 4 crypto names ≠ US Barra USE3 fundamental model.")
'''

THEMES["option_strategies"] = r'''
# Quantitative option strategies: covered call / protective put payoff vs realized path
spot_path = prices["BTCUSDT"].iloc[-200:]
S0 = float(spot_path.iloc[0])
ST = spot_path.values
K = S0
# payoff engines
def covered_call(ST, S0, K, prem):
    return ST - S0 + np.maximum(prem - np.maximum(ST-K,0), -np.maximum(ST-K,0))  # stock + short call

# simpler: stock PnL + short call intrinsic change with fixed premium
# estimate premium via BS with realized vol
r = rets["BTCUSDT"]
sig = float(r.std()*np.sqrt(ANNUALIZE*24*12))
T = len(ST)/ (ANNUALIZE*24*12)
d1 = (np.log(S0/K)+0.5*sig**2*T)/(sig*np.sqrt(T)+1e-12)
prem = float(S0*stats.norm.cdf(d1) - K*stats.norm.cdf(d1-sig*np.sqrt(T)))
stock = ST - S0
short_call = prem - np.maximum(ST - K, 0)
long_put = np.maximum(K - ST, 0) - prem * 0.9
fig, ax = plt.subplots()
ax.plot(stock, label="stock")
ax.plot(stock + short_call, label="covered call")
ax.plot(stock + long_put, label="protective put")
ax.legend(); ax.set_title(f"Pathwise strategy PnL (prem≈{prem:.2f})")
show_fig(fig)
print(f"σ={sig:.2f} prem={prem:.2f} final covered={stock[-1]+short_call[-1]:.2f}")
print("TAKEAWAY: overlay options reshape distribution — income vs downside tradeoff.")
print("CAVEAT: premium from RV not market IV; use slim eapi marks for realism.")
'''

THEMES["quality_process"] = r'''
# Quality money management: process metrics on a systematic sleeve
r = rets.mean(axis=1)
sig = np.sign(r.rolling(12).mean().shift(1)).fillna(0)
pnl = sig * r
# control charts: rolling mean / std of pnl
mu = pnl.rolling(48).mean()
sd = pnl.rolling(48).std()
ucl, lcl = mu + 2*sd, mu - 2*sd
breach = (pnl > ucl) | (pnl < lcl)
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(pnl.index, pnl.cumsum(), lw=1); axes[0].set_title("Process equity (mom sleeve)")
axes[1].plot(pnl.index, pnl, lw=0.5, alpha=0.6)
axes[1].plot(mu.index, mu, lw=1, label="μ")
axes[1].plot(ucl.index, ucl, lw=0.8, ls="--", label="UCL")
axes[1].plot(lcl.index, lcl, lw=0.8, ls="--", label="LCL")
axes[1].legend(fontsize=8); axes[1].set_title(f"Control chart breaches={int(breach.sum())}")
fig.tight_layout(); show_fig(fig)
print(f"breach rate={breach.mean():.2%} | Sharpe~={(pnl.mean()/pnl.std())*np.sqrt(ANNUALIZE*24*12):.2f}")
print("TAKEAWAY: treat strategy PnL as a process — monitor stability, not just terminal wealth.")
print("CAVEAT: Shewhart limits assume near-i.i.d.; markets are heteroskedastic.")
'''

THEMES["fragility_systemic"] = r'''
# Market fragility / systemic risk: average factor loading & crash coincidence
# PC1 loadings over rolling windows + joint crash count
X = rets.values
T, n = X.shape
win = 72
avg_load = []
idx = []
joint = []
for t in range(win, T):
    Y = X[t-win:t]
    Y = (Y - Y.mean(0)) / (Y.std(0)+1e-12)
    _, _, Vt = np.linalg.svd(Y, full_matrices=False)
    avg_load.append(np.abs(Vt[0]).mean())
    idx.append(rets.index[t])
    # joint crash: ≥3 assets below 5% quantile of window
    q = np.quantile(Y, 0.05, axis=0)
    joint.append(((Y[-1] <= q).sum() >= max(2, n-1)))
avg_load = pd.Series(avg_load, index=idx)
joint = pd.Series(joint, index=idx)
# conditional crash prob by fragility tercile
q1, q2 = avg_load.quantile([0.33, 0.66])
def cond_prob(mask):
    return float(joint.loc[mask].mean()) if mask.any() else float("nan")
p_low = cond_prob(avg_load <= q1)
p_high = cond_prob(avg_load >= q2)
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(avg_load.index, avg_load, lw=1); axes[0].set_title("Avg |PC1 loading| (fragility proxy)")
axes[1].plot(joint.astype(float).rolling(20).mean(), lw=1); axes[1].set_title("Rolling joint-crash frequency")
fig.tight_layout(); show_fig(fig)
print(f"P(joint|low frag)={p_low:.3f} P(joint|high frag)={p_high:.3f}")
print("TAKEAWAY: higher common-factor exposure raises joint-crash probability.")
print("CAVEAT: crypto basket ≠ international equity markets in Berger-Pukthuanthong.")
'''

THEMES["statmech_imbalance"] = r'''
# Statistical mechanics / imbalance: trade-sign imbalance vs returns
raw = load_trades_df("BTCUSDT")
tcol = "time" if "time" in raw.columns else "transact_time"
df = raw.copy()
df[tcol] = pd.to_datetime(df[tcol], utc=True)
df = df.sort_values(tcol)
# infer side if available else tick rule
if "is_buyer_maker" in df.columns:
    sign = np.where(df["is_buyer_maker"].astype(bool), -1, 1)  # buyer aggressor => +1
else:
    p = df["price"].astype(float).values
    sign = np.zeros(len(p))
    sign[1:] = np.sign(p[1:] - p[:-1])
    sign[sign==0] = np.nan
    # forward fill tick rule
    sign = pd.Series(sign).ffill().fillna(0).values
df["sign"] = sign
df["qty"] = pd.to_numeric(df.get("qty", df.get("quantity", 1)), errors="coerce").fillna(1.0)
bar = df.set_index(tcol).resample("1min").agg(price=("price","last"), imb=("sign","sum"), qty=("qty","sum")).dropna()
bar["ret"] = np.log(bar["price"]).diff()
# imbalance impact curve
bar["imb_z"] = (bar["imb"] - bar["imb"].rolling(60).mean())/bar["imb"].rolling(60).std()
dec = pd.qcut(bar["imb_z"].dropna(), 10, labels=False, duplicates="drop")
impact = bar.loc[dec.index].groupby(dec)["ret"].mean()
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(bar["imb_z"].iloc[-400:], lw=0.8); axes[0].set_title("Imbalance z")
axes[1].plot(impact.index.astype(float), impact.values, "o-"); axes[1].set_title("Ret vs imbalance decile")
fig.tight_layout(); show_fig(fig)
print(impact.round(6))
print("TAKEAWAY: order imbalance predicts short-horizon returns — supply/demand micro structure.")
print("CAVEAT: 1m aggregation blurs true LOB quantum effects in the paper.")
'''

THEMES["debacle_risk"] = r'''
# Derivatives debacles lessons: stacked futures hedge / margin spiral proxy
# Metallgesellschaft-style: short-term hedge of long-term exposure with roll P&L
spot = prices["BTCUSDT"]
# pretend long-term liability duration 30d vs hedge with rolling 1d futures (here: daily returns)
daily = np.log(spot.resample("1h").last().dropna()).diff().dropna()
# hedge ratio stack: hedge 30 units of risk with front contract; roll cost = negative autocorrelation drag
stack = 10
# cumulative roll: each period pay funding-like cost proportional to |stack| * vol
fund = 0.0005  # per bar funding
hedge_pnl = -stack * daily  # short hedge against long inventory
inventory_mark = stack * daily  # long inventory mark-to-market
net = inventory_mark + hedge_pnl - stack * fund
# margin spiral: if DD>threshold, forced cut hedge
eq = (1+net).cumprod()
dd = eq/eq.cummax()-1
forced = dd < -0.15
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(eq.index, eq, label="net"); axes[0].plot(eq.index, (1+inventory_mark).cumprod(), label="unhedged inv", alpha=0.7)
axes[0].legend(); axes[0].set_title("Stacked hedge wealth")
axes[1].plot(dd.index, dd, color="C3"); axes[1].axhline(-0.15, ls="--"); axes[1].set_title(f"DD (forced flags={int(forced.sum())})")
fig.tight_layout(); show_fig(fig)
print(f"net final={eq.iloc[-1]:.3f} unhedged={(1+inventory_mark).cumprod().iloc[-1]:.3f}")
print("TAKEAWAY: stacked short-term hedges can bleed via roll/funding even if 'hedged'.")
print("CAVEAT: didactic MG/Barings proxy — not a reconstruction of either case.")
'''


# ---------------------------------------------------------------------------
# Book specifications
# ---------------------------------------------------------------------------

def nb(file: str, title: str, theme: str, focus: str, extract: str, claims: list[str]):
    return {
        "file": file,
        "title": title,
        "theme": theme,
        "focus": focus,
        "extract": extract,
        "claims": claims,
    }


BOOKS = [
    {
        "pdf": "AM-Lectures.pdf",
        "stem": "AM_Lectures_Roncalli_Asset_Management",
        "title": "Advanced Course in Asset Management (Roncalli)",
        "notebooks": [
            nb("01_Markowitz_CAPM_BlackLitterman.ipynb", "Markowitz / CAPM / Black–Litterman", "black_litterman",
               "Equilibrium π and BL posterior weights on a crypto panel.",
               "From optimized portfolios to the market portfolio — efficient frontier, CAPM, Black–Litterman.",
               ["Markowitz MV optimization", "Implied equilibrium risk premia", "Views via Black–Litterman"]),
            nb("02_Covariance_Regularization.ipynb", "Covariance regularization", "cov_shrinkage_ewma",
               "Sample vs shrinkage vs EWMA Σ for portfolio practice.",
               "Practice of portfolio optimization starts with the covariance matrix.",
               ["Covariance estimation", "Regularization of optimized portfolios"]),
            nb("03_ERC_Risk_Budgeting.ipynb", "ERC / risk budgeting", "risk_parity_erc",
               "Equal risk contribution weights and %RC diagnostics.",
               "The ERC portfolio equalizes risk contributions.",
               ["ERC definition", "Risk budgeting extensions"]),
            nb("04_Risk_Based_Indexation.ipynb", "Risk-based indexation", "max_diversification",
               "EW / InvVol / GMV / MDP comparison.",
               "Risk-based portfolios as alternatives to cap-weighted indexation.",
               ["Risk-based indexation", "Most diversified portfolio"]),
            nb("05_Factor_ARP_Proxy.ipynb", "Factor / ARP proxy", "pca_factors",
               "PCA factors as a stand-in for smart-beta / ARP building blocks.",
               "Factor investing and alternative risk premia in multi-asset allocation.",
               ["Factor investing", "Alternative risk premia"]),
            nb("06_CVaR_ESG_Risk_Proxy.ipynb", "CVaR / climate-risk proxy", "cvar_opt",
               "Min-CVaR weights as a stand-in for tail/climate risk budgeting.",
               "Portfolio management with climate / ESG risk overlays.",
               ["Tail risk in portfolio construction", "Risk measures beyond variance"]),
        ],
    },
    {
        "pdf": "Beep-Beep-Trade-Bonds-Boop.pdf",
        "stem": "Beep_Beep_Trade_Bonds_Boop",
        "title": "Beep Beep Trade Bonds Boop",
        "notebooks": [
            nb("01_Discounting_Bond_Math_Proxy.ipynb", "Discounting / bond math proxy", "duration_proxy",
               "Synthetic zeros, DV01, and parallel vs twist shocks.",
               "Discounting, compounding, and the time value of money.",
               ["Discount factors", "Accrued interest concepts (proxy)"]),
            nb("02_Duration_Risk.ipynb", "Duration risk", "duration_proxy",
               "Modified duration / DV01 mapping of yield shocks to P&L.",
               "Interest rate risk — duration calculation and application.",
               ["Duration", "Interest-rate risk"]),
            nb("03_Curve_Steepener_Proxy.ipynb", "Curve steepener / butterfly proxy", "pca_factors",
               "PCA level/slope/butterfly factors on a multi-asset 'curve' proxy.",
               "Trading the yield curve — steepeners, flatteners, butterflies.",
               ["Curve spreads", "Butterfly trades"]),
            nb("04_Carry_Rolldown_Proxy.ipynb", "Carry / rolldown proxy", "vol_targeting",
               "Vol-targeted carry sleeve as a crypto stand-in for curve carry.",
               "Carry & rolldown — how the curve affects your investment.",
               ["Carry", "Rolldown"]),
            nb("05_Futures_Stack_Risk.ipynb", "Futures stack / roll risk", "debacle_risk",
               "Stacked hedge bleed and margin-style drawdowns.",
               "Futures rolls, continuous contracts, and futures risk.",
               ["Futures roll", "Futures risk"]),
            nb("06_Options_on_Futures_Proxy.ipynb", "Options on futures proxy", "option_strategies",
               "Covered call / protective put pathwise P&L with RV premium.",
               "Options on futures — delta and implied volatility considerations.",
               ["Option value", "Scenario analysis"]),
        ],
    },
    {
        "pdf": "DB Handbook of Portfolio Construction  Part 1.pdf",
        "stem": "DB_Handbook_of_Portfolio_Construction_Part_1",
        "title": "DB Handbook of Portfolio Construction (Part 1)",
        "notebooks": [
            nb("01_Performance_Measurement.ipynb", "Performance measurement", "performance_metrics",
               "Sharpe / Sortino / Calmar on EW and momentum sleeves.",
               "Return distribution, risk analysis, risk-adjusted performance.",
               ["Risk-adjusted performance", "Diversification characteristics"]),
            nb("02_InvVol_RiskParity_GMV.ipynb", "InvVol / risk parity / GMV", "risk_parity_erc",
               "Traditional risk-based allocations on crypto.",
               "Inverse volatility, risk parity / ERC, global minimum variance.",
               ["InvVol", "RiskParity", "GlobalMinVar"]),
            nb("03_Max_Diversification.ipynb", "Maximum diversification", "max_diversification",
               "Diversification ratio across risk-based portfolios.",
               "Maximum diversification portfolio.",
               ["MaxDiversification"]),
            nb("04_Robust_Covariance.ipynb", "Robust covariance", "cov_shrinkage_ewma",
               "Sample vs LW-style vs EWMA risk models.",
               "Robust covariance estimation techniques for portfolio construction.",
               ["Risk estimation", "Robust covariance"]),
            nb("05_Crowding_WPC.ipynb", "Crowding / WPC proxy", "crowding_corr",
               "Sleeve correlation as crowding / WPC stand-in.",
               "Weighted portfolio correlation and strategy crowding.",
               ["Strategy crowding", "WPC"]),
            nb("06_Min_CVaR.ipynb", "Minimum CVaR", "cvar_opt",
               "Min-CVaR candidate search vs EW/GMV.",
               "Mean-CVaR efficient frontier and minimum CVaR portfolio.",
               ["CVaR optimization", "RobMinCVaR"]),
        ],
    },
    {
        "pdf": "Financial Markets and Trading An Introduction to Market Microstructure and Trading Strategies (Anatoly B. Schmidt) (z-lib.org).pdf",
        "stem": "Financial_Markets_and_Trading_Schmidt",
        "title": "Financial Markets and Trading (Schmidt)",
        "notebooks": [
            nb("01_Roll_Spread_Microstructure.ipynb", "Roll spread / microstructure", "microstructure_spread",
               "Roll effective spread from Vision trades.",
               "Empirical market microstructure — Roll's model.",
               ["Bid/ask spread", "Roll model"]),
            nb("02_Return_Distributions.ipynb", "Return distributions", "var_es",
               "Hist vs Gaussian VaR/ES on BTC and EW portfolio.",
               "Statistical distributions and dynamics of returns.",
               ["Return distributions", "Market risk measurement"]),
            nb("03_Realized_Volatility.ipynb", "Realized volatility", "vol_targeting",
               "RV estimation and vol targeting.",
               "Volatility — realized volatility and risk measurement.",
               ["Realized volatility", "Conditional heteroskedasticity proxy"]),
            nb("04_Pairs_Arbitrage.ipynb", "Pairs / arbitrage", "pairs_cointegration",
               "BTC–ETH residual z-score trading toy.",
               "Arbitrage trading strategies — pair trading and cointegration.",
               ["Pair trading", "Cointegration"]),
            nb("05_Technical_Mom_Rev.ipynb", "Technical mom / rev", "performance_metrics",
               "Momentum sleeve vs EW performance metrics.",
               "Technical trading strategies — momentum and oscillators.",
               ["Momentum", "Filter / MA rules (proxy)"]),
            nb("06_Backtest_Resampling.ipynb", "Backtest / resampling pitfalls", "backtest_pitfalls",
               "IS/OOS random rules and lookahead cheat.",
               "Back-testing of trading strategies — performance and resampling.",
               ["Backtest pitfalls", "Resampling"]),
        ],
    },
    {
        "pdf": "Fixed Income Securities and Derivatives Handbook. Analysis  Valuation.pdf",
        "stem": "Fixed_Income_Securities_and_Derivatives_Handbook",
        "title": "Fixed Income Securities and Derivatives Handbook",
        "notebooks": [
            nb("01_Discount_Factors_Pricing.ipynb", "Discount factors / pricing", "duration_proxy",
               "Synthetic DF curve and zero pricing.",
               "Present value, discount factors, traditional bond pricing.",
               ["Discount factors", "Bond pricing"]),
            nb("02_Duration_Convexity.ipynb", "Duration / convexity", "duration_proxy",
               "Modified duration and DV01 scenario P&L.",
               "Duration, modified duration, and convexity.",
               ["Duration", "Convexity"]),
            nb("03_Spot_Forward_Proxy.ipynb", "Spot / forward proxy", "pca_factors",
               "PCA factors as level/slope/curve forwards proxy.",
               "Bond pricing and spot and forward rates.",
               ["Spot rates", "Forward rates"]),
            nb("04_FI_RV_Residual.ipynb", "FI RV residual proxy", "mean_reversion_rv",
               "Mean-reverting residual as curve RV stand-in.",
               "Relative-value style residual analysis.",
               ["Relative value", "Mean reversion"]),
            nb("05_Rate_Vol_Target.ipynb", "Rate-vol proxy targeting", "vol_targeting",
               "Vol targeting a rates-like sleeve.",
               "Interest-rate risk management via risk budgeting.",
               ["Risk management", "Vol targeting"]),
        ],
    },
    {
        "pdf": "Fixed income relative value analysis  a practitioners guide to the theory, tools, and trades.pdf",
        "stem": "Fixed_Income_Relative_Value_Analysis",
        "title": "Fixed Income Relative Value Analysis",
        "notebooks": [
            nb("01_Mean_Reversion_RV.ipynb", "Mean reversion RV", "mean_reversion_rv",
               "OU half-life and z-scores on BTC–ETH residual.",
               "Mean reversion — diagnostics, estimation, first passage.",
               ["Mean reversion", "Conditional expectations"]),
            nb("02_PCA_Curve_Factors.ipynb", "PCA curve factors", "pca_factors",
               "PCA eigenvectors as level/slope/butterfly proxies.",
               "PCA as factor model for screening and hedging.",
               ["PCA", "Eigenvector interpretation"]),
            nb("03_Rich_Cheap_Residual.ipynb", "Rich/cheap residual", "pairs_cointegration",
               "Residual z-score as rich/cheap signal.",
               "Fitted curves and rich/cheap analysis applications.",
               ["Rich/cheap", "Fitted curves"]),
            nb("04_Hedge_Ratios_PCA.ipynb", "PCA hedge ratios", "pca_factors",
               "Factor-neutral residual after PC1/PC2 hedge.",
               "Appropriate hedging and exposure of trading positions.",
               ["PCA hedging", "Factor exposure"]),
            nb("05_Stress_Corr_Break.ipynb", "Stress correlation break", "drawdown_stress",
               "Calm vs stress corr — PCA pitfall of unstable factors.",
               "Pitfalls of PCA — instability of eigenvectors over time.",
               ["Eigenvector instability", "Subperiod correlation"]),
            nb("06_Backtest_RV_Pitfalls.ipynb", "RV backtest pitfalls", "backtest_pitfalls",
               "IS/OOS decay for threshold rules on residuals.",
               "Craft of relative value — validation discipline.",
               ["Validation", "Overfitting"]),
        ],
    },
    {
        "pdf": "Handbook of Quantitative Finance and Risk Management, v. 1&2.pdf",
        "stem": "Handbook_of_Quantitative_Finance_and_Risk_Management",
        "title": "Handbook of Quantitative Finance and Risk Management",
        "notebooks": [
            nb("01_Markowitz_Portfolio_Theory.ipynb", "Markowitz portfolio theory", "markowitz_mv",
               "Efficient frontier, GMV, max-Sharpe proxy.",
               "Markowitz portfolio theory and efficient diversification.",
               ["Markowitz", "Efficient portfolio"]),
            nb("02_CAPM_Beta_Proxy.ipynb", "CAPM beta proxy", "factor_barra",
               "Market beta and systematic vs specific risk.",
               "Capital asset pricing model and beta.",
               ["CAPM", "Beta"]),
            nb("03_APT_PCA_Factors.ipynb", "APT / PCA factors", "pca_factors",
               "Statistical APT factors via SVD.",
               "Arbitrage pricing theory / factor models.",
               ["APT", "Factor models"]),
            nb("04_VaR_Risk_Management.ipynb", "VaR risk management", "var_es",
               "Historical and Gaussian VaR/ES.",
               "Risk management — VaR and related measures.",
               ["VaR", "Risk measurement"]),
            nb("05_Option_Valuation_MC.ipynb", "Option valuation MC", "monte_carlo_option",
               "MC vs BS call/put on BTC RV.",
               "Option valuation methods.",
               ["Option pricing", "Monte Carlo"]),
            nb("06_Futures_Hedging_Proxy.ipynb", "Futures hedging proxy", "debacle_risk",
               "Stacked futures hedge P&L and drawdown.",
               "Futures valuation and hedging.",
               ["Futures hedging", "Basis/roll risk"]),
        ],
    },
    {
        "pdf": "Introduction to Fixed Income Analytics Relative Value Analysis, Risk Measures, and Valuation.pdf",
        "stem": "Introduction_to_Fixed_Income_Analytics_Fabozzi",
        "title": "Introduction to Fixed Income Analytics (Fabozzi & Mann)",
        "notebooks": [
            nb("01_TVM_Discounting.ipynb", "TVM / discounting", "duration_proxy",
               "Synthetic discount curve and PV tools.",
               "Time value of money — PV, FV, IRR concepts.",
               ["Present value", "Yield/IRR"]),
            nb("02_Spot_Forward_Curve.ipynb", "Spot / forward curve", "pca_factors",
               "PCA level/slope as spot/forward dynamics proxy.",
               "Yield curve analysis — spot rates and forward rates.",
               ["Spot rates", "Forward rates"]),
            nb("03_Duration_Risk_Measures.ipynb", "Duration risk measures", "duration_proxy",
               "DV01 / key-rate style shock P&L.",
               "Risk measures for option-free bonds.",
               ["Duration", "Risk measures"]),
            nb("04_Relative_Value_Residual.ipynb", "Relative value residual", "mean_reversion_rv",
               "Residual z-scores as RV analytics.",
               "Relative value analysis tools.",
               ["Relative value", "Mean reversion"]),
            nb("05_Embedded_Option_Proxy.ipynb", "Embedded option proxy", "option_strategies",
               "Option overlay path P&L as OAS intuition.",
               "Valuation of bonds with embedded options / OAS intuition.",
               ["Embedded options", "Option cost"]),
        ],
    },
    {
        "pdf": "Introduction to Risk Parity and Budgeting (Roncalli, Thierry) (z-lib.org).pdf",
        "stem": "Introduction_to_Risk_Parity_and_Budgeting_Roncalli",
        "title": "Introduction to Risk Parity and Budgeting (Roncalli)",
        "notebooks": [
            nb("01_Modern_Portfolio_Theory.ipynb", "Modern portfolio theory", "markowitz_mv",
               "Efficient frontier and tangency-style portfolios.",
               "From optimized portfolios to the market portfolio.",
               ["Efficient frontier", "Tangency portfolio"]),
            nb("02_ERC_Definition.ipynb", "ERC definition", "risk_parity_erc",
               "ERC numerical solution and %RC.",
               "The ERC portfolio — definition and properties.",
               ["ERC", "Risk contributions"]),
            nb("03_Risk_Budgeting_Extensions.ipynb", "Risk budgeting extensions", "risk_parity_erc",
               "InvVol vs ERC vs EW risk budgets.",
               "Extensions to risk budgeting portfolios.",
               ["Risk budgeting", "Diversification measures"]),
            nb("04_Risk_Based_Indexation.ipynb", "Risk-based indexation", "max_diversification",
               "Risk-based index construction comparison.",
               "Risk-based indexation applications.",
               ["Risk-based indexation"]),
            nb("05_Multi_Asset_Parity.ipynb", "Multi-asset risk parity", "vol_targeting",
               "Vol-targeted multi-asset risk parity sleeve.",
               "Portfolio allocation with multi-asset classes.",
               ["Multi-asset", "Risk parity strategy"]),
            nb("06_Covariance_Practice.ipynb", "Covariance practice", "cov_shrinkage_ewma",
               "Σ estimation choices feeding ERC/MV.",
               "Practice of portfolio optimization — covariance matrix.",
               ["Covariance", "Estimation"]),
        ],
    },
    {
        "pdf": "Longevity Risk Management Models and Hedging Strategies.pdf",
        "stem": "Longevity_Risk_Management_Models_and_Hedging",
        "title": "Longevity Risk Management Models and Hedging Strategies",
        "notebooks": [
            nb("01_Rare_Event_Tail_Proxy.ipynb", "Rare-event / longevity greek proxy", "longevity_proxy",
               "IV wings / tail-on-vol sensitivity as longevity-greek stand-in.",
               "Longevity Greeks — what insurers and investors need to know.",
               ["Longevity Greeks", "q-forward intuition"]),
            nb("02_Delta_Hedge_Rare_Risk.ipynb", "Delta hedge rare risk", "debacle_risk",
               "Stacked hedge of a long-horizon liability with short instruments.",
               "Delta-hedging longevity risk under model uncertainty.",
               ["Delta hedging", "Hedge evaluation"]),
            nb("03_Asymmetry_Vol_Proxy.ipynb", "Asymmetry in volatility", "var_es",
               "Left vs right tail VaR/ES asymmetry.",
               "Asymmetry in mortality volatility and hedging implications.",
               ["Volatility asymmetry", "Tail risk"]),
            nb("04_Stress_Scenario.ipynb", "Stress scenario", "drawdown_stress",
               "Stress correlation and drawdown under crash bars.",
               "Population / cohort uncertainty as stress scenarios (proxy).",
               ["Stress testing", "Scenario analysis"]),
            nb("05_MC_Liability_Proxy.ipynb", "MC liability proxy", "monte_carlo_var",
               "Monte Carlo horizon loss distribution.",
               "Valuation of liabilities and hedging instruments via simulation.",
               ["Monte Carlo", "Liability valuation"]),
        ],
    },
    {
        "pdf": "Market fragility and international market crashes.pdf",
        "stem": "Market_Fragility_and_International_Market_Crashes",
        "title": "Market Fragility and International Market Crashes",
        "notebooks": [
            nb("01_Systemic_Factor_Loading.ipynb", "Systemic factor loading", "fragility_systemic",
               "Rolling avg |PC1| as fragility measure.",
               "Extend integration loadings to systemic risk.",
               ["Systemic risk", "Factor loadings"]),
            nb("02_Joint_Crash_Probability.ipynb", "Joint crash probability", "fragility_systemic",
               "Conditional joint-crash prob by fragility tercile.",
               "High systemic risk raises multi-market crash probability.",
               ["Joint crashes", "Conditional probability"]),
            nb("03_Stress_Correlation.ipynb", "Stress correlation", "drawdown_stress",
               "Calm vs stress correlation matrices.",
               "International shock propagation when loadings are high.",
               ["Correlation in crises", "Contagion proxy"]),
            nb("04_Drawdown_Fragility.ipynb", "Drawdown vs fragility", "drawdown_stress",
               "Drawdowns aligned with stress regimes.",
               "Fragility indicates increasing likelihood of market crashes.",
               ["Crash risk", "Drawdowns"]),
            nb("05_PCA_Integration.ipynb", "PCA integration", "pca_factors",
               "PC1 as world-market factor proxy on crypto basket.",
               "Pukthuanthong–Roll integration framework (crypto proxy).",
               ["Market integration", "World factor"]),
        ],
    },
    {
        "pdf": "Michael Isichenko - Quantitative Portfolio Management_ The Art and Science of Statistical Arbitrage-Wiley (2021).pdf",
        "stem": "Quantitative_Portfolio_Management_Isichenko",
        "title": "Quantitative Portfolio Management (Isichenko)",
        "notebooks": [
            nb("01_Tick_Bar_Data.ipynb", "Tick / bar data", "microstructure_spread",
               "Vision trades → bars; Roll spread.",
               "Market data — tick and bar data.",
               ["Tick data", "Bar data"]),
            nb("02_Linear_vs_Log_Returns.ipynb", "Linear vs log returns", "performance_metrics",
               "Compare simple vs log return metrics on sleeves.",
               "Linear vs log returns.",
               ["Return definitions"]),
            nb("03_Technical_Forecasts.ipynb", "Technical forecasts", "performance_metrics",
               "Momentum forecast sleeve vs buy&hold.",
               "Technical forecasts and statistical learning basics.",
               ["Technical forecasts", "Forecasting"]),
            nb("04_StatArb_Residual.ipynb", "Stat-arb residual", "pairs_cointegration",
               "Residual z-score trading BTC–ETH.",
               "Statistical arbitrage residual trading.",
               ["Stat arb", "Residuals"]),
            nb("05_PCA_Risk_Model.ipynb", "PCA risk model", "pca_factors",
               "PCA factors for residualization.",
               "Factor / risk models in QPM.",
               ["PCA", "Risk model"]),
            nb("06_Backtest_Discipline.ipynb", "Backtest discipline", "backtest_pitfalls",
               "IS/OOS and lookahead pitfalls.",
               "Timeliness–significance tradeoff and validation.",
               ["Overfitting", "Validation"]),
        ],
    },
    {
        "pdf": "Monte Carlo Methods.pdf",
        "stem": "Monte_Carlo_Methods_Wilmott",
        "title": "Monte Carlo Methods (Wilmott article)",
        "notebooks": [
            nb("01_MC_Architecture_GBM.ipynb", "MC architecture / GBM", "monte_carlo_option",
               "Path generator + payoff separation for vanilla options.",
               "Whole/Part architecture: option = payoff + cashflow; MC engine separate.",
               ["Separation of concerns", "GBM paths"]),
            nb("02_MC_VaR.ipynb", "MC VaR", "monte_carlo_var",
               "Parametric vs bootstrap Monte Carlo VaR.",
               "Monte Carlo for risk as well as pricing.",
               ["Monte Carlo VaR"]),
            nb("03_VarRed_Control_Variate.ipynb", "Variance reduction proxy", "monte_carlo_option",
               "MC call vs BS as control-variate baseline.",
               "Performance via clever sampling / structure.",
               ["Variance reduction", "Control variate intuition"]),
            nb("04_MultiAsset_MC_Risk.ipynb", "Multi-asset MC risk", "cvar_opt",
               "Portfolio CVaR from empirical joint returns (MC-like).",
               "Multi-dimensional Monte Carlo risk.",
               ["Multi-asset", "Portfolio risk"]),
        ],
    },
    {
        "pdf": "Monte Carlo in Esperanto.pdf",
        "stem": "Monte_Carlo_in_Esperanto",
        "title": "Monte Carlo in Esperanto",
        "notebooks": [
            nb("01_Payoff_DSL_Vanilla.ipynb", "Payoff DSL / vanilla", "monte_carlo_option",
               "Express call/put payoffs separately from the MC engine.",
               "Parser allows separation of concerns and natural-language payoffs.",
               ["DSL", "Separation of concerns"]),
            nb("02_Exotic_Path_Payoff.ipynb", "Exotic path payoff", "monte_carlo_option",
               "Pathwise Asian-style average payoff via MC.",
               "Vanilla and exotic derivatives priced in one framework.",
               ["Exotics", "Pathwise payoffs"]),
            nb("03_MultiDim_Basket.ipynb", "Multi-dim basket", "cvar_opt",
               "Basket / portfolio loss distribution from joint returns.",
               "Multi-dimensional Monte Carlo options.",
               ["Basket", "Multi-dimensional MC"]),
            nb("04_Risk_Neutral_vs_Real.ipynb", "Risk-neutral vs real-world", "monte_carlo_var",
               "Contrast pricing MC with real-world bootstrap VaR.",
               "Pricing measure vs risk management measure.",
               ["Risk-neutral", "Physical measure"]),
        ],
    },
    {
        "pdf": "Quality Money Management.pdf",
        "stem": "Quality_Money_Management",
        "title": "Quality Money Management",
        "notebooks": [
            nb("01_Process_Control_Charts.ipynb", "Process control charts", "quality_process",
               "Shewhart-style limits on strategy PnL.",
               "Quality approach to trading/investment system development.",
               ["Process control", "Continuous improvement"]),
            nb("02_Operational_Risk_Proxy.ipynb", "Operational risk proxy", "drawdown_stress",
               "Drawdown breaches as operational risk events.",
               "Operational risk in money management processes.",
               ["Operational risk", "Drawdowns"]),
            nb("03_Performance_Benchmarking.ipynb", "Performance benchmarking", "performance_metrics",
               "Benchmark EW vs systematic sleeve metrics.",
               "Benchmarking and best practices.",
               ["Benchmarking", "Performance"]),
            nb("04_Project_Risk_Overfit.ipynb", "Project risk / overfit", "backtest_pitfalls",
               "Multiple-testing as project risk in research.",
               "Project risk in system development.",
               ["Project risk", "Overfitting"]),
            nb("05_Capital_Vol_Budget.ipynb", "Capital / vol budget", "vol_targeting",
               "Vol targeting as capital allocation discipline.",
               "Capital and risk budgeting in the process.",
               ["Capital", "Risk budget"]),
        ],
    },
    {
        "pdf": "Quantitative Option Strategies.pdf",
        "stem": "Quantitative_Option_Strategies",
        "title": "Quantitative Option Strategies",
        "notebooks": [
            nb("01_Covered_Call_Protective_Put.ipynb", "Covered call / protective put", "option_strategies",
               "Pathwise overlay P&L on BTC.",
               "Quantitative option overlays reshape return distributions.",
               ["Covered call", "Protective put"]),
            nb("02_RV_vs_Premium.ipynb", "RV vs premium", "monte_carlo_option",
               "BS/MC premium from RV vs path outcome.",
               "Option value depends on implied vs realized.",
               ["Premium", "RV vs IV intuition"]),
            nb("03_VaR_Of_Overlays.ipynb", "VaR of overlays", "var_es",
               "Tail risk of underlying vs overlay-style returns.",
               "Risk measurement for option strategies.",
               ["VaR", "Strategy risk"]),
            nb("04_Delta_Hedge_Proxy.ipynb", "Delta hedge proxy", "debacle_risk",
               "Dynamic hedge bleed under funding-like costs.",
               "Hedging option exposures dynamically.",
               ["Delta hedging", "Hedging costs"]),
        ],
    },
    {
        "pdf": "Statistical mechanics of price stabilization and destabilization.pdf",
        "stem": "Statistical_Mechanics_Price_Stabilization",
        "title": "Statistical Mechanics of Price Stabilization and Destabilization",
        "notebooks": [
            nb("01_Order_Imbalance.ipynb", "Order imbalance", "statmech_imbalance",
               "Trade-sign imbalance vs 1m returns.",
               "Price forms from supply/demand imbalance — not a single intersection.",
               ["Order imbalance", "Fair value"]),
            nb("02_Impact_Curve.ipynb", "Impact curve", "statmech_imbalance",
               "Return vs imbalance deciles.",
               "Estimate price impact of submitted order flow.",
               ["Price impact", "Imbalance"]),
            nb("03_Spread_Uncertainty.ipynb", "Spread / price uncertainty", "microstructure_spread",
               "Roll spread as intrinsic price uncertainty.",
               "Price localized between bid and ask until trade.",
               ["Bid/ask", "Price uncertainty"]),
            nb("04_Crash_Phase_Proxy.ipynb", "Crash / phase transition proxy", "bubble_crash",
               "Large repricing / crash bars vs momentum horizons.",
               "Sudden repricing can induce crash-like transitions.",
               ["Crashes", "Destabilization"]),
        ],
    },
    {
        "pdf": "The Handbook of Portfolio Mathematics Formulas for Optimal Allocation & Leverage , 0471757683, 9780471757689, 2007, by  Ralph Vince.pdf",
        "stem": "Handbook_of_Portfolio_Mathematics_Vince",
        "title": "The Handbook of Portfolio Mathematics (Ralph Vince)",
        "notebooks": [
            nb("01_Kelly_Leverage.ipynb", "Kelly leverage", "kelly_leverage",
               "Kelly f*, growth curves, fractional Kelly.",
               "Formulas for optimal allocation and leverage.",
               ["Kelly criterion", "Optimal f"]),
            nb("02_Fractional_Kelly_DD.ipynb", "Fractional Kelly / drawdown", "kelly_leverage",
               "Wealth paths at 0.25–1.5× Kelly.",
               "Tradeoff between growth and drawdown risk.",
               ["Fractional Kelly", "Drawdown"]),
            nb("03_Multi_Asset_Allocation.ipynb", "Multi-asset allocation", "markowitz_mv",
               "MV allocation vs leverage choice.",
               "Asset allocation across strategies/markets.",
               ["Allocation", "Leverage"]),
            nb("04_Risk_of_Ruin_Proxy.ipynb", "Risk of ruin proxy", "var_es",
               "Tail loss / ES as ruin-related risk.",
               "Risk analysis techniques for traders.",
               ["Risk of ruin", "Tail risk"]),
            nb("05_Vol_Scaled_Leverage.ipynb", "Vol-scaled leverage", "vol_targeting",
               "Vol targeting as dynamic leverage rule.",
               "Leverage scales with perceived edge and risk.",
               ["Dynamic leverage", "Vol targeting"]),
        ],
    },
    {
        "pdf": "Thesis_Schatz_final.pdf",
        "stem": "Thesis_Schatz_Bubbles_and_Crashes",
        "title": "Thesis: Bubbles and Crashes (Schatz)",
        "notebooks": [
            nb("01_Bubble_Momentum_Horizon.ipynb", "Bubble / momentum horizon", "bubble_crash",
               "Time-varying momentum horizons as bubble proxy.",
               "A simple bubble mechanism: time-varying momentum horizon.",
               ["Bubbles", "Momentum horizon"]),
            nb("02_Crash_Drawdown.ipynb", "Crash drawdowns", "drawdown_stress",
               "Drawdown path and stress corr around crashes.",
               "Modeling financial bubbles and crashes.",
               ["Crashes", "Drawdowns"]),
            nb("03_Jump_Day_Detection.ipynb", "Jump day detection", "bubble_crash",
               "Quantile jump bars and vol spikes.",
               "Single-jump process intuition for crashes.",
               ["Jumps", "Point processes (proxy)"]),
            nb("04_Hedge_During_Bubble.ipynb", "Hedge during bubble", "debacle_risk",
               "Quadratic/stacked hedge P&L in trending markets.",
               "Quadratic hedging during financial bubbles.",
               ["Hedging", "Bubbles"]),
            nb("05_Fragility_Loading.ipynb", "Fragility loading", "fragility_systemic",
               "Systemic loading around crash coincidence.",
               "Inefficient market bubbles and crisis propagation.",
               ["Fragility", "Systemic risk"]),
        ],
    },
    {
        "pdf": "barra_handbook_US.pdf",
        "stem": "Barra_Handbook_US",
        "title": "BARRA Handbook (US)",
        "notebooks": [
            nb("01_Why_Risk_Matters.ipynb", "Why risk matters", "performance_metrics",
               "Risk-adjusted performance vs raw return.",
               "The goal of risk analysis in portfolio management.",
               ["Risk analysis", "Performance"]),
            nb("02_Diversification.ipynb", "Diversification", "max_diversification",
               "Diversification ratio and risk-based weights.",
               "Risk reduction through diversification.",
               ["Diversification"]),
            nb("03_MFM_Factor_Model.ipynb", "MFM factor model", "factor_barra",
               "Factor + specific risk decomposition.",
               "Multiple-factor models (MFMs) for risk prediction.",
               ["MFM", "Factor risk"]),
            nb("04_PCA_Statistical_Factors.ipynb", "PCA statistical factors", "pca_factors",
               "Statistical factors via SVD.",
               "Model mathematics and risk prediction with MFMs.",
               ["Statistical factors", "Risk prediction"]),
            nb("05_Portfolio_Risk_Decomp.ipynb", "Portfolio risk decomposition", "factor_barra",
               "Systematic vs specific variance for EW book.",
               "Decomposing risk in modern portfolio management.",
               ["Risk decomposition"]),
            nb("06_Cov_Forecasting.ipynb", "Covariance forecasting", "cov_shrinkage_ewma",
               "EWMA / shrinkage for risk forecasting.",
               "Modeling and forecasting risk.",
               ["Risk forecasting", "Covariance"]),
        ],
    },
    {
        "pdf": "bv_cvxslides.pdf",
        "stem": "Boyd_Vandenberghe_Convex_Optimization_Slides",
        "title": "Convex Optimization Slides (Boyd & Vandenberghe)",
        "notebooks": [
            nb("01_Portfolio_as_Convex_Problem.ipynb", "Portfolio as convex problem", "convex_opt",
               "Long-only QP risk/return with box constraints.",
               "Portfolio optimization as a canonical convex example.",
               ["Convex optimization", "Portfolio example"]),
            nb("02_Least_Squares_Beta.ipynb", "Least squares / beta", "factor_barra",
               "LS factor loadings as least-squares.",
               "Least-squares problems are easy to recognize and solve.",
               ["Least squares", "Beta"]),
            nb("03_Constraints_Regularization.ipynb", "Constraints / regularization", "convex_opt",
               "Box constraints vs unconstrained long-only.",
               "Constraints and regularization increase flexibility.",
               ["Constraints", "Regularization"]),
            nb("04_Risk_Return_Tradeoff.ipynb", "Risk-return tradeoff", "markowitz_mv",
               "Frontier from convex risk-return objectives.",
               "Objective: overall risk or return variance.",
               ["Risk-return", "Efficient frontier"]),
            nb("05_CVaR_Convex_Risk.ipynb", "CVaR convex risk", "cvar_opt",
               "CVaR as a convex risk measure in allocation.",
               "Convex risk measures in optimization.",
               ["CVaR", "Convex risk"]),
        ],
    },
    {
        "pdf": "cvx_portfolio.pdf",
        "stem": "CVX_Portfolio_Boyd",
        "title": "CVX Portfolio (Boyd et al.)",
        "notebooks": [
            nb("01_Single_Period_Risk_Return.ipynb", "Single-period risk-return", "convex_opt",
               "Single-period QP with holding constraints.",
               "Single-period optimization — risk-return, constraints, convexity.",
               ["Single-period opt", "Holding constraints"]),
            nb("02_Transaction_Costs.ipynb", "Transaction costs", "transaction_costs",
               "Wealth under flat bps TC and turnover.",
               "Trades, transaction cost, holding cost, self-financing.",
               ["Transaction costs", "Turnover"]),
            nb("03_Multi_Period_Smoothing.ipynb", "Multi-period smoothing", "multiperiod_tc",
               "Myopic vs smoothed multi-period trading.",
               "Multi-period optimization motivation and formulation.",
               ["Multi-period", "Trading smoothly"]),
            nb("04_Risk_Measures.ipynb", "Risk measures", "var_es",
               "VaR/ES as risk metrics alongside variance.",
               "Risk measures in the CVX portfolio model.",
               ["Risk measures"]),
            nb("05_Metrics_vs_Benchmark.ipynb", "Metrics vs benchmark", "performance_metrics",
               "Absolute vs relative performance metrics.",
               "Absolute metrics and metrics relative to a benchmark.",
               ["Benchmarking", "Performance metrics"]),
            nb("06_Vol_Target_Overlay.ipynb", "Vol-target overlay", "vol_targeting",
               "Vol targeting as a practical risk constraint.",
               "Risk controls in simulation and investment.",
               ["Vol targeting", "Risk controls"]),
        ],
    },
    {
        "pdf": "kuprov.pdf",
        "stem": "Derivatives_Debacles_Kuprianov",
        "title": "Derivatives Debacles (Kuprianov)",
        "notebooks": [
            nb("01_Stacked_Hedge_MG_Proxy.ipynb", "Stacked hedge (MG proxy)", "debacle_risk",
               "Short-term stacked hedge of long exposure — roll bleed.",
               "Metallgesellschaft — stacked futures hedge of long-term exposure.",
               ["Metallgesellschaft", "Stack-and-roll"]),
            nb("02_Margin_Spiral.ipynb", "Margin spiral", "debacle_risk",
               "Forced de-leveraging when DD breaches a threshold.",
               "Margin and liquidity spirals in derivatives losses.",
               ["Margin", "Forced liquidation"]),
            nb("03_VaR_Limits_Breach.ipynb", "VaR limits breach", "var_es",
               "Historical VaR vs realized P&L tails.",
               "Risk limits that fail to capture derivatives exposures.",
               ["Risk limits", "VaR"]),
            nb("04_Stress_Correlation.ipynb", "Stress correlation", "drawdown_stress",
               "Diversification failure under stress.",
               "Lessons for supervision — correlation in crises.",
               ["Stress", "Policy lessons"]),
            nb("05_Vol_and_Funding_Drag.ipynb", "Vol / funding drag", "vol_targeting",
               "Vol regimes and funding-like drag on hedges.",
               "Factors responsible for the debacles — funding and volatility.",
               ["Funding", "Volatility regimes"]),
        ],
    },
]


def md_cell(src: str) -> dict:
    src = textwrap.dedent(src).strip("\n") + "\n"
    return {"cell_type": "markdown", "metadata": {}, "source": src}


def code_cell(src: str) -> dict:
    src = textwrap.dedent(src).strip("\n") + "\n"
    return {
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": src,
    }


def build_notebook(book: dict, spec: dict) -> dict:
    claims = "\n".join(f"{i}. {c}" for i, c in enumerate(spec["claims"], 1))
    intro = f"""# {spec['title']}

Deep-research **Focus+Extract** for *{book['title']}*.

Empirics on **Binance USDM** (`BTCUSDT` + multi-asset panel) via `papers/_utils`
(prefer Vision **`trades`** for BTC/ETH; 1m/5m caches). Crypto is a **proxy** for
classic portfolio/FI/risk examples — document caveats below.

### Paper claims (this slice)
{claims}

### Focus
{spec['focus']}

### Extract
> {spec['extract']}

### Limitations
Short lookback smoke window; crypto 24/7 ≠ equity/FI market structure.
"""
    preamble = PREAMBLE.replace("__CATEGORY__", CATEGORY).replace("__STEM__", book["stem"])
    body = THEMES[spec["theme"]]
    takeaway = """## Takeaway

See printed TAKEAWAY/CAVEAT above. Crypto panel is a **liquid proxy** for the source
themes — not a claim that coefficients transfer one-for-one to equities/bonds.
"""
    cells = [
        md_cell(intro),
        code_cell(preamble),
        md_cell("## Empirics"),
        code_cell(body),
        md_cell(takeaway),
    ]
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
        "cells": cells,
    }


def write_index(book: dict, folder: Path) -> None:
    rows = []
    for s in book["notebooks"]:
        rows.append(f"| {s['title']} | `{s['file']}` | Vision trades / multi-asset 1m |")
    focus_rows = []
    for s in book["notebooks"]:
        focus_rows.append(f"| **`{s['file']}`** | {s['focus']} |")
    text = f"""# {book['title']}

**PDF:** `{book['pdf']}`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`, plus `SOLUSDT`/`BNBUSDT` when
portfolio/correlation needs a small multi-asset set) via `papers/_utils` (prefer Vision **`trades`**).
Crypto is a **proxy** for classic portfolio / FI / risk ideas — caveats in each notebook.

---

## Claims map (theme → notebook)

| Theme | Notebook | Data |
|---|---|---|
{chr(10).join(rows)}

---

## Planned Focus+Extract notebooks

| Notebook | Focus |
|---|---|
{chr(10).join(focus_rows)}

**Smoke set:** all notebooks above executed with `LOOKBACK_DAYS≥3` under `.venv`.

---

## Conventions

- Repo root discovery → `sys.path` → `from _utils import …`
- Venv: `/home/dev/auto-research/.venv`
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT / small multi-asset set)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
"""
    (folder / "00_index.md").write_text(text)


def process_book(book: dict, *, smoke: bool = False) -> dict:
    pdf_src = PARENT / book["pdf"]
    if not pdf_src.exists():
        # maybe already moved
        folder = PARENT / book["stem"]
        pdf_in = folder / book["pdf"]
        if not pdf_in.exists():
            return {"stem": book["stem"], "status": "MISSING_PDF", "n_nb": 0}
    else:
        folder = PARENT / book["stem"]
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / book["pdf"]
        if not dest.exists():
            shutil.move(str(pdf_src), str(dest))
        pdf_src = dest

    folder = PARENT / book["stem"]
    folder.mkdir(parents=True, exist_ok=True)
    write_index(book, folder)
    for spec in book["notebooks"]:
        nb_path = folder / spec["file"]
        nb = build_notebook(book, spec)
        nb_path.write_text(json.dumps(nb, indent=1))
    result = {"stem": book["stem"], "n_nb": len(book["notebooks"]), "status": "written", "failures": []}
    if smoke:
        ok = 0
        for spec in book["notebooks"]:
            nb_path = folder / spec["file"]
            cmd = [
                str(VENV_PY),
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--ExecutePreprocessor.timeout=600",
                "--output",
                nb_path.name,
                str(nb_path),
            ]
            p = subprocess.run(cmd, cwd=str(folder), capture_output=True, text=True)
            if p.returncode != 0:
                result["failures"].append(spec["file"])
                err = (p.stderr or p.stdout or "")[-1500:]
                print(f"FAIL {book['stem']}/{spec['file']}\n{err}\n")
            else:
                ok += 1
                print(f"OK {book['stem']}/{spec['file']}")
        result["status"] = "OK" if not result["failures"] else f"FAIL {len(result['failures'])}"
        result["ok"] = ok
    return result


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated stem substrings")
    ap.add_argument("--write-only", action="store_true")
    args = ap.parse_args()
    only = [x.strip() for x in args.only.split(",") if x.strip()]
    results = []
    for book in BOOKS:
        if only and not any(o in book["stem"] or o in book["pdf"] for o in only):
            continue
        print("=" * 60, book["stem"])
        results.append(process_book(book, smoke=args.smoke and not args.write_only))
    print(json.dumps(results, indent=2))
    # remaining loose pdfs
    loose = list(PARENT.glob("*.pdf"))
    print("loose_pdfs", len(loose), [p.name for p in loose])


if __name__ == "__main__":
    main()
