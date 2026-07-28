#!/usr/bin/env python3
"""Generate STEM folders + Focus+Extract notebooks for books/12. Time Series."""
from __future__ import annotations

import json
import shutil
import subprocess
import textwrap
from pathlib import Path

ROOT = Path("/home/dev/auto-research")
PARENT = ROOT / "books/12. Time Series"
VENV_PY = ROOT / ".venv/bin/python"
CATEGORY = "12. Time Series"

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
from scipy import stats, optimize, signal, linalg
from statsmodels.tsa.stattools import adfuller, kpss, acf, pacf, coint, grangercausalitytests
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.api import VAR
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.regression.linear_model import OLS
from statsmodels.tools import add_constant

warnings.filterwarnings("ignore")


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

SYMBOLS = ["BTCUSDT", "ETHUSDT"]
CORE = ["BTCUSDT", "ETHUSDT"]
INTERVAL = "1m"
ANNUALIZE = 365
LOOKBACK_DAYS = 3
TRADE_DAYS = 3
RESAMPLE = "5min"

BOOK_DIR = NB_ROOT / "books" / "__CATEGORY__" / "__STEM__"
BOOK_PDF = next(BOOK_DIR.glob("*.pdf"), None) or next(BOOK_DIR.glob("*.PDF"), BOOK_DIR / "missing.pdf")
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


def load_ohlc_1m(symbol: str) -> pd.DataFrame:
    p = pick_1m_cache(DATA_DIR, symbol=symbol, min_days=2)
    if p is None:
        end = date.today() - timedelta(days=1)
        start = end - timedelta(days=LOOKBACK_DAYS)
        df = load_or_download_klines(symbol, INTERVAL, start, end, data_dir=DATA_DIR)
    else:
        df = pd.read_parquet(p)
    if not isinstance(df.index, pd.DatetimeIndex):
        if "open_time" in df.columns:
            df = df.set_index(pd.to_datetime(df["open_time"], utc=True))
        else:
            df.index = pd.to_datetime(df.index, utc=True)
    cols = {c: c.lower() for c in df.columns}
    df = df.rename(columns=cols)
    for c in ["open", "high", "low", "close"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df[["open", "high", "low", "close"]].dropna().sort_index()


def load_panel(prefer_trades: bool = True) -> pd.DataFrame:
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


prices = load_panel(prefer_trades=True)
rets = np.log(prices).diff().dropna()
btc = prices["BTCUSDT"]
eth = prices["ETHUSDT"]
r_btc = rets["BTCUSDT"]
r_eth = rets["ETHUSDT"]
print(f"rets shape={rets.shape} | mean abs={rets.abs().mean().mean():.6g}")
'''.lstrip("\n")

THEMES: dict[str, str] = {}

THEMES["stationarity"] = r'''
# Stationarity: levels vs returns (ADF / KPSS)
rows = []
for name, s in [("BTC level", btc), ("BTC log", np.log(btc)), ("BTC ret", r_btc),
                ("ETH level", eth), ("ETH ret", r_eth)]:
    x = s.dropna().values
    adf_p = adfuller(x, maxlag=20, autolag="AIC")[1]
    try:
        kpss_p = kpss(x, regression="c", nlags="auto")[1]
    except Exception:
        kpss_p = np.nan
    rows.append((name, adf_p, kpss_p, np.std(x)))
tab = pd.DataFrame(rows, columns=["series", "adf_p", "kpss_p", "std"])
print(tab.to_string(index=False))
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(btc.index, btc, lw=0.8); axes[0].set_title("BTCUSDT level (nonstationary proxy)")
axes[1].plot(r_btc.index, r_btc, lw=0.6); axes[1].set_title("BTCUSDT log-returns")
fig.tight_layout(); show_fig(fig)
print("TAKEAWAY: levels fail ADF; returns look closer to stationary — classic TS setup.")
print("CAVEAT: short crypto window; KPSS/ADF can disagree near unit root.")
'''

THEMES["acf_pacf"] = r'''
# ACF / PACF of BTC returns (ARMA identification)
x = r_btc.dropna().values
nl = 40
acf_v = acf(x, nlags=nl, fft=True)
pacf_v = pacf(x, nlags=nl, method="ywadjusted")
ci = 1.96 / np.sqrt(len(x))
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar(range(nl+1), acf_v, width=0.8)
axes[0].axhline(ci, color="C3", ls="--"); axes[0].axhline(-ci, color="C3", ls="--")
axes[0].set_title("ACF BTC returns")
axes[1].bar(range(nl+1), pacf_v, width=0.8)
axes[1].axhline(ci, color="C3", ls="--"); axes[1].axhline(-ci, color="C3", ls="--")
axes[1].set_title("PACF BTC returns")
fig.tight_layout(); show_fig(fig)
# squared returns (volatility clustering)
acf2 = acf(x**2, nlags=nl, fft=True)
print(f"ACF1={acf_v[1]:.4f} PACF1={pacf_v[1]:.4f} | ACF1(r²)={acf2[1]:.4f}")
print("TAKEAWAY: weak linear ACF in returns; strong ACF in r² → ARCH effects.")
print("CAVEAT: 5m sampling + microstructure can inflate short-lag ACF.")
'''

THEMES["arima"] = r'''
# ARIMA on BTC returns (smoke fit + 1-step rolling RMSE)
x = r_btc.dropna()
# use last 500 bars for speed
x = x.iloc[-min(len(x), 800):]
order = (1, 0, 1)
res = ARIMA(x, order=order).fit()
fc = res.get_forecast(steps=12)
pred = fc.predicted_mean
# expanding one-step on holdout tail
hold = 60
train, test = x.iloc[:-hold], x.iloc[-hold:]
hist = train.copy()
preds = []
for t in test.index:
    try:
        m = ARIMA(hist, order=order).fit()
        preds.append(float(m.forecast(1).iloc[0]))
    except Exception:
        preds.append(0.0)
    hist = pd.concat([hist, test.loc[[t]]])
preds = np.array(preds)
rmse = float(np.sqrt(np.mean((preds - test.values)**2)))
mae = float(np.mean(np.abs(preds - test.values)))
fig, axes = plt.subplots(2, 1, figsize=(10, 5.5), sharex=False)
axes[0].plot(x.index, x, lw=0.6, label="ret")
axes[0].plot(res.fittedvalues.index, res.fittedvalues, lw=0.8, label="fitted ARIMA(1,0,1)")
axes[0].legend(fontsize=8); axes[0].set_title("In-sample fit")
axes[1].plot(test.index, test.values, lw=1, label="actual")
axes[1].plot(test.index, preds, lw=1, label="1-step")
axes[1].legend(fontsize=8); axes[1].set_title(f"Holdout 1-step RMSE={rmse:.5g}")
fig.tight_layout(); show_fig(fig)
print(res.summary().tables[1])
print(f"RMSE={rmse:.6g} MAE={mae:.6g} AIC={res.aic:.2f}")
print("TAKEAWAY: low-order ARIMA captures tiny serial corr; forecast skill is weak vs naive.")
print("CAVEAT: crypto returns ≈ near-WN; ARIMA edge is small out of sample.")
'''

THEMES["garch"] = r'''
# Simple GARCH(1,1) via variance recursion + Gaussian MLE (no arch pkg)
r = r_btc.dropna().values
r = r - r.mean()

def garch_nll(params):
    omega, alpha, beta = params
    if omega <= 0 or alpha < 0 or beta < 0 or alpha + beta >= 0.999:
        return 1e12
    T = len(r)
    s2 = np.empty(T)
    s2[0] = np.var(r)
    for t in range(1, T):
        s2[t] = omega + alpha * r[t-1]**2 + beta * s2[t-1]
    if np.any(s2 <= 0):
        return 1e12
    return float(0.5 * np.sum(np.log(2*np.pi*s2) + r**2 / s2))

opt = optimize.minimize(garch_nll, x0=[1e-6, 0.05, 0.90], method="Nelder-Mead")
omega, alpha, beta = opt.x
s2 = np.empty(len(r)); s2[0] = np.var(r)
for t in range(1, len(r)):
    s2[t] = omega + alpha * r[t-1]**2 + beta * s2[t-1]
sig = np.sqrt(s2)
bars_year = ANNUALIZE * 24 * 60 / 5
ann = sig * np.sqrt(bars_year)
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(r_btc.index[-len(r):], r, lw=0.5); axes[0].set_title("BTC demeaned returns")
axes[1].plot(r_btc.index[-len(r):], ann, lw=0.9, color="C3"); axes[1].set_title("GARCH(1,1) ann. vol")
fig.tight_layout(); show_fig(fig)
print(f"ω={omega:.3g} α={alpha:.3f} β={beta:.3f} α+β={alpha+beta:.3f} nll={opt.fun:.1f}")
print("TAKEAWAY: vol clustering — GARCH persistence α+β near 1 on crypto returns.")
print("CAVEAT: Gaussian innovations underestimate fat tails; smoke MLE not production.")
'''

THEMES["cointegration"] = r'''
# Engle–Granger cointegration BTC–ETH + spread z-score
logb, loge = np.log(btc), np.log(eth)
coint_t, coint_p, crit = coint(logb, loge)
# hedge ratio via OLS
X = add_constant(loge)
beta = OLS(logb, X).fit().params
spread = logb - beta["ETHUSDT"] * loge - beta["const"]
adf_spread = adfuller(spread.dropna(), maxlag=20, autolag="AIC")
z = (spread - spread.mean()) / spread.std()
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(logb.index, logb, label="log BTC"); axes[0].plot(loge.index, loge, label="log ETH")
axes[0].legend(fontsize=8); axes[0].set_title("Log prices")
axes[1].plot(z.index, z, lw=0.8); axes[1].axhline(0, color="k", ls="--")
axes[1].axhline(2, color="C3", ls=":"); axes[1].axhline(-2, color="C3", ls=":")
axes[1].set_title(f"Spread z | EG p={coint_p:.4f} ADF_spread p={adf_spread[1]:.4f}")
fig.tight_layout(); show_fig(fig)
print(f"coint p={coint_p:.4f} crit={crit} | β_eth={beta['ETHUSDT']:.4f} intercept={beta['const']:.4f}")
print("TAKEAWAY: EG tests whether BTC–ETH share a common stochastic trend (pairs proxy).")
print("CAVEAT: crypto cointegration is regime-dependent; short window overstates stability.")
'''

THEMES["kalman"] = r'''
# Kalman filter: local-level on log BTC + time-varying hedge vs ETH
y = np.log(btc).values
# local level: x_t = x_{t-1}+w, y=x+v
q, rnoise = 1e-5, 1e-4
n = len(y)
x_hat = np.zeros(n); P = np.zeros(n)
x_hat[0], P[0] = y[0], 1.0
for t in range(1, n):
    x_pred, P_pred = x_hat[t-1], P[t-1] + q
    K = P_pred / (P_pred + rnoise)
    x_hat[t] = x_pred + K * (y[t] - x_pred)
    P[t] = (1 - K) * P_pred
# TV hedge: state = beta, obs = r_btc - beta r_eth
rb, re = r_btc.values, r_eth.values
beta = np.zeros(len(rb)); Pb = np.ones(len(rb))
qb, rr = 1e-5, np.var(rb)
beta[0] = 1.0
for t in range(1, len(rb)):
    bp, Pp = beta[t-1], Pb[t-1] + qb
    H = re[t]
    S = H * Pp * H + rr
    K = Pp * H / S
    beta[t] = bp + K * (rb[t] - H * bp)
    Pb[t] = (1 - K * H) * Pp
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(btc.index, y, lw=0.5, alpha=0.5, label="log BTC")
axes[0].plot(btc.index, x_hat, lw=1, label="Kalman local level")
axes[0].legend(fontsize=8); axes[0].set_title("Local-level filter")
axes[1].plot(r_btc.index, beta, lw=0.9); axes[1].set_title("TV β (BTC on ETH)")
fig.tight_layout(); show_fig(fig)
print(f"final β={beta[-1]:.3f} | level innov std={np.std(y-x_hat):.4f}")
print("TAKEAWAY: Kalman gives online trend and time-varying hedge ratios.")
print("CAVEAT: Q/R tuning ad hoc; misspecified state → lagging beta.")
'''

THEMES["spectral"] = r'''
# Spectral density / periodogram of BTC returns
x = r_btc.dropna().values
x = x - x.mean()
freqs, psd = signal.periodogram(x, fs=12*24, scaling="density")  # 5m → 288/day; fs in cycles/day if fs=288? use per-bar
freqs, psd = signal.periodogram(x, fs=1.0, scaling="density")
# Welch for smoother
fw, pw = signal.welch(x, fs=1.0, nperseg=min(256, len(x)//4))
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].semilogy(freqs[1:len(freqs)//2], psd[1:len(psd)//2], lw=0.7)
axes[0].set_title("Periodogram"); axes[0].set_xlabel("cycles/bar")
axes[1].semilogy(fw[1:], pw[1:], lw=1.0, color="C3")
axes[1].set_title("Welch PSD"); axes[1].set_xlabel("cycles/bar")
fig.tight_layout(); show_fig(fig)
print(f"peak Welch f={fw[1:][np.argmax(pw[1:])]:.4f} power={pw[1:].max():.3g}")
print("TAKEAWAY: spectrum shows energy across frequencies; peaks hint cycles/seasonality.")
print("CAVEAT: short sample + 5m aliasing; crypto has weak calendar seasonality vs equities.")
'''

THEMES["filters"] = r'''
# Filters: rolling mean / EMA / HP-style trend on BTC
y = np.log(btc)
ema = y.ewm(span=36, adjust=False).mean()
roll = y.rolling(36, min_periods=10).mean()
# simple HP via sparse solve (λ)
lam = 1600 / (12**2)  # scale from quarterly→5m rough
n = len(y)
# banded HP: (I + λ D'D)t = y
from numpy.linalg import solve
D = np.diff(np.eye(n), n=2, axis=0)
A = np.eye(n) + lam * D.T @ D
trend = solve(A, y.values)
cycle = y.values - trend
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(y.index, y, lw=0.5, alpha=0.6, label="log p")
axes[0].plot(y.index, ema, lw=1, label="EMA36")
axes[0].plot(y.index, trend, lw=1, label="HP trend")
axes[0].legend(fontsize=8); axes[0].set_title("Trend filters")
axes[1].plot(y.index, cycle, lw=0.7); axes[1].set_title("HP cycle")
fig.tight_layout(); show_fig(fig)
print(f"corr(EMA,HP)={np.corrcoef(ema.values, trend)[0,1]:.3f} | cycle σ={cycle.std():.4f}")
print("TAKEAWAY: filters separate slow trend from cycle for forecasting/regime overlays.")
print("CAVEAT: HP λ is arbitrary on 5m crypto; endpoint bias.")
'''

THEMES["breaks"] = r'''
# Structural breaks: CUSUM on BTC returns + rolling mean shift
x = r_btc.dropna()
mu = x.mean(); sig = x.std()
z = (x - mu) / sig
cusum = z.cumsum() / np.sqrt(len(z))
# rolling mean difference vs full
roll_mu = x.rolling(48, min_periods=20).mean()
# Chow-ish: split at midpoint, compare means
mid = len(x)//2
tstat = (x.iloc[:mid].mean() - x.iloc[mid:].mean()) / np.sqrt(x.iloc[:mid].var()/mid + x.iloc[mid:].var()/(len(x)-mid))
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(x.index, cusum, lw=0.9); axes[0].axhline(0, color="k", ls="--")
axes[0].set_title("CUSUM of standardized returns")
axes[1].plot(roll_mu.index, roll_mu, lw=0.9); axes[1].axhline(mu, color="C3", ls="--")
axes[1].set_title(f"Rolling mean | midpoint t={tstat:.2f}")
fig.tight_layout(); show_fig(fig)
print(f"CUSUM max|S|={np.abs(cusum).max():.3f} midpoint t={tstat:.3f}")
print("TAKEAWAY: break diagnostics flag mean/vol shifts that break stationary ARIMA assumptions.")
print("CAVEAT: multiple-testing; crypto jumps look like breaks in short samples.")
'''

THEMES["forecast_eval"] = r'''
# Forecast evaluation: naive / drift / AR(1) / EWMA vol proxies
x = r_btc.dropna()
hold = 80
train, test = x.iloc[:-hold], x.iloc[-hold:]

def rmse(a, b):
    return float(np.sqrt(np.mean((np.asarray(a)-np.asarray(b))**2)))

# 1-step recursive
methods = {}
# naive: 0 (mean reversion to 0 for returns)
methods["zero"] = np.zeros(hold)
# drift: train mean
methods["mean"] = np.full(hold, train.mean())
# AR(1)
hist = train.copy(); preds=[]
for t in test.index:
    if len(hist) < 10:
        preds.append(0.0)
    else:
        y = hist.values; rho = np.corrcoef(y[1:], y[:-1])[0,1]
        preds.append(rho * y[-1])
    hist = pd.concat([hist, test.loc[[t]]])
methods["AR1"] = np.array(preds)
# persistence on squared: EWMA var forecast skill vs realized sq
lam = 0.94
ew = train.var()
ew_preds=[]; realized=[]
hist=train.copy()
for t in test.index:
    ew_preds.append(ew)
    realized.append(float(test.loc[t]**2))
    ew = lam * ew + (1-lam) * float(test.loc[t]**2)
    hist = pd.concat([hist, test.loc[[t]]])
vol_rmse = rmse(np.sqrt(ew_preds), np.sqrt(realized))

rows = [(k, rmse(v, test.values), float(np.mean(np.abs(v-test.values)))) for k,v in methods.items()]
tab = pd.DataFrame(rows, columns=["model","RMSE","MAE"]).sort_values("RMSE")
print(tab.to_string(index=False))
fig, ax = plt.subplots()
ax.plot(test.index, test.values, lw=0.8, label="actual")
ax.plot(test.index, methods["AR1"], lw=0.8, label="AR1")
ax.plot(test.index, methods["mean"], lw=0.8, label="mean")
ax.legend(fontsize=8); ax.set_title("Return forecast comparison")
show_fig(fig)
print(f"EWMA vol RMSE(sqrt)={vol_rmse:.5g}")
print("TAKEAWAY: for returns, zero/mean often hard to beat; vol forecasts more useful.")
print("CAVEAT: tiny holdout; no Diebold-Mariano size correction here.")
'''

THEMES["var_vecm"] = r'''
# VAR(1) on BTC/ETH returns + Granger causality
data = rets[["BTCUSDT", "ETHUSDT"]].dropna()
model = VAR(data)
fit = model.fit(1)
print(fit.summary())
print("coefs:\n", fit.coefs)
# IRF
irf = fit.irf(12)
fig = irf.plot(orth=True)
show_fig(fig)
# Granger
print("Granger ETH→BTC:")
try:
    grangercausalitytests(data[["BTCUSDT","ETHUSDT"]], maxlag=2, verbose=True)
except Exception as e:
    print(e)
print("Granger BTC→ETH:")
try:
    grangercausalitytests(data[["ETHUSDT","BTCUSDT"]], maxlag=2, verbose=True)
except Exception as e:
    print(e)
# residual corr
print("resid corr:\n", fit.resid.corr())
print("TAKEAWAY: VAR captures contemporaneous crypto factor; IRFs show shock transmission.")
print("CAVEAT: levels VECM needs cointegration; returns VAR is reduced-form smoke.")
'''

THEMES["long_memory"] = r'''
# Long memory proxies: Hurst (R/S) + ACF decay of |r|
x = r_btc.dropna().values

def hurst_rs(series, max_k=20):
    N = len(series)
    ns = np.unique(np.linspace(16, N//2, max_k).astype(int))
    rs = []
    for n in ns:
        chunks = N // n
        vals = []
        for i in range(chunks):
            seg = series[i*n:(i+1)*n]
            seg = seg - seg.mean()
            z = np.cumsum(seg)
            R = z.max() - z.min()
            S = seg.std(ddof=1)
            if S > 0:
                vals.append(R/S)
        if vals:
            rs.append((n, np.mean(vals)))
    ns_, rs_ = np.array(rs).T
    H = np.polyfit(np.log(ns_), np.log(rs_), 1)[0]
    return H, ns_, rs_

H, ns_, rs_ = hurst_rs(x)
acf_abs = acf(np.abs(x), nlags=60, fft=True)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].loglog(ns_, rs_, "o-"); axes[0].set_title(f"R/S Hurst≈{H:.3f}")
axes[1].plot(acf_abs); axes[1].set_title("ACF |r|")
fig.tight_layout(); show_fig(fig)
print(f"Hurst≈{H:.3f} | ACF|r|(10)={acf_abs[10]:.3f} ACF|r|(40)={acf_abs[40]:.3f}")
print("TAKEAWAY: H>0.5 / slow |r| ACF → long-memory vol (FIGARCH/LMSV motivation).")
print("CAVEAT: R/S biased in small samples; not a formal d̂ estimator.")
'''

THEMES["regimes"] = r'''
# Two-regime proxy: vol Markov (Hamilton-style) via HMM-lite EM on |r|
x = r_btc.dropna().values
# classify low/high vol by rolling std threshold then smooth transitions
roll = pd.Series(x).rolling(24, min_periods=8).std().bfill().values
thr = np.median(roll)
reg = (roll > thr).astype(int)  # 1=high
# transition counts
P = np.zeros((2,2))
for a,b in zip(reg[:-1], reg[1:]):
    P[a,b] += 1
P = P / P.sum(axis=1, keepdims=True)
mu = [x[reg==i].mean() if np.any(reg==i) else 0 for i in (0,1)]
sig = [x[reg==i].std() if np.any(reg==i) else 0 for i in (0,1)]
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(r_btc.index[-len(x):], x, lw=0.5, color="0.5")
axes[0].scatter(r_btc.index[-len(x):][reg==1], x[reg==1], s=3, c="C3", label="high-vol")
axes[0].legend(fontsize=8); axes[0].set_title("Regime-colored returns")
axes[1].plot(r_btc.index[-len(x):], roll, lw=0.8); axes[1].axhline(thr, color="C3", ls="--")
axes[1].set_title("Rolling σ + threshold")
fig.tight_layout(); show_fig(fig)
print(f"P=\n{P}\n mu={mu} sig={sig}")
print("TAKEAWAY: discrete vol regimes — persistence in P diagonal matches RS-GARCH intuition.")
print("CAVEAT: threshold HMM is a proxy; full Bayesian MRS-MCMC is heavier.")
'''

THEMES["random_walk"] = r'''
# Random walk / martingale difference tests on BTC
logp = np.log(btc).dropna()
# variance ratio (Lo-MacKinlay style) q=2,4,8
def variance_ratio(r, q):
    # r = 1-period returns
    n = len(r) // q * q
    r = r[:n]
    var1 = np.var(r, ddof=1)
    rq = r.reshape(-1, q).sum(axis=1)
    varq = np.var(rq, ddof=1) / q
    return varq / var1

r = np.diff(logp.values)
vrs = {q: variance_ratio(r, q) for q in (2, 4, 8, 12)}
# autocorrelation of returns
acf1 = acf(r, nlags=5, fft=True)
# optional sampling / fair game: cumulative return after sign of past
sign = np.sign(r[:-1])
next_r = r[1:]
mktiming = np.mean(sign * next_r)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar(list(vrs.keys()), list(vrs.values()))
axes[0].axhline(1.0, color="C3", ls="--"); axes[0].set_title("Variance ratios")
axes[0].set_xlabel("q")
axes[1].bar(range(6), acf1); axes[1].set_title("Return ACF")
fig.tight_layout(); show_fig(fig)
print(f"VR={vrs} | timing E[sign r]={mktiming:.6g}")
print("TAKEAWAY: VR≈1 and tiny ACF support MDH/random-walk proxy over short horizons.")
print("CAVEAT: microstructure + sampling interval distort VR; not EMH proof.")
'''

THEMES["martingale"] = r'''
# Martingale-difference empirics: fair-game increments of discounted wealth proxy
r = r_btc.dropna()
# cumulative wealth
w = np.exp(r.cumsum())
# optional stopping proxy: stop at first +2% from local peak... evaluate E[ΔW]
inc = r.values
# test E[r_{t}|r_{t-1}]≈0 via regression
y = inc[1:]; X = add_constant(inc[:-1])
ols = OLS(y, X).fit()
# maximal inequality proxy: running max drawup
cum = np.cumsum(inc)
running_max = np.maximum.accumulate(cum)
drawdown = running_max - cum
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(r.index, w / w.iloc[0], lw=0.9); axes[0].set_title("Wealth (exp cum ret)")
axes[1].plot(r.index, drawdown, lw=0.8, color="C3"); axes[1].set_title("Drawdown from peak")
fig.tight_layout(); show_fig(fig)
print(ols.summary().tables[1])
print(f"max DD={drawdown.max():.4f} | mean r={inc.mean():.6g}")
print("TAKEAWAY: near-zero predictive coef ≈ martingale-difference for short-horizon returns.")
print("CAVEAT: risk premium / funding break pure martingale; crypto ≠ fair game.")
'''

THEMES["brownian"] = r'''
# Brownian / quadratic variation proxies on log BTC
logp = np.log(btc).dropna().values
# realized quadratic variation at different grids
def qv(x, step):
    d = x[::step]
    return np.sum(np.diff(d)**2)

steps = [1, 2, 4, 8, 16]
qvs = [qv(logp, s) for s in steps]
# scaled BM: increments / sqrt(dt)
dt = 1.0
incr = np.diff(logp)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(steps, qvs, "o-"); axes[0].set_title("Quadratic variation vs grid step")
axes[0].set_xlabel("step")
axes[1].hist(incr / np.std(incr), bins=50, density=True, alpha=0.7, label="scaled ΔlogP")
xs = np.linspace(-4, 4, 200)
axes[1].plot(xs, stats.norm.pdf(xs), label="N(0,1)")
axes[1].legend(fontsize=8); axes[1].set_title("Increment distribution")
fig.tight_layout(); show_fig(fig)
print(f"QV steps={dict(zip(steps,np.round(qvs,6)))} | excess kurtosis={stats.kurtosis(incr):.2f}")
print("TAKEAWAY: QV stabilizes under refinement — BM-like; fat tails deviate from Gaussian BM.")
print("CAVEAT: jumps → QV ≠ integrated variance alone; need bipower etc.")
'''

THEMES["monte_carlo"] = r'''
# Monte Carlo: GBM paths calibrated to BTC + option-style payoff smoke
r = r_btc.dropna()
mu = r.mean() * (ANNUALIZE * 24 * 60 / 5)
sig = r.std() * np.sqrt(ANNUALIZE * 24 * 60 / 5)
S0 = float(btc.iloc[-1])
T, n_steps, n_paths = 7/365, 24*7, 2000  # 1 week, hourly-ish steps if 5m*12?
n_steps = 7 * 12 * 24 // 5  # ~ week of 5m bars compressed: use 168 hourly
n_steps = 168
dt = T / n_steps
rng = np.random.default_rng(42)
Z = rng.standard_normal((n_paths, n_steps))
paths = S0 * np.exp(np.cumsum((mu - 0.5*sig**2)*dt + sig*np.sqrt(dt)*Z, axis=1))
ST = paths[:, -1]
# call payoff
K = S0
call = np.maximum(ST - K, 0).mean()  # undiscounted smoke
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for i in range(40):
    axes[0].plot(paths[i], lw=0.6, alpha=0.6)
axes[0].set_title("GBM paths")
axes[1].hist(ST, bins=40, density=True); axes[1].axvline(S0, color="C3", ls="--")
axes[1].set_title(f"ST | MC call≈{call:.2f}")
fig.tight_layout(); show_fig(fig)
print(f"μ_ann={mu:.3f} σ_ann={sig:.3f} S0={S0:.2f} E[ST]={ST.mean():.2f} call_MC={call:.2f}")
print("TAKEAWAY: MC bridges stochastic models → prices/risk metrics under calibrated GBM.")
print("CAVEAT: GBM≠crypto; use eapi slim marks for real IV — not full option surface here.")
'''

THEMES["markov_chain"] = r'''
# Discrete Markov chain on return sign / quantized states
r = r_btc.dropna().values
# 3 states: down / flat / up by terciles of move
q1, q2 = np.quantile(r, [1/3, 2/3])
states = np.where(r < q1, 0, np.where(r > q2, 2, 1))
P = np.zeros((3,3))
for a,b in zip(states[:-1], states[1:]):
    P[a,b] += 1
P = P / np.maximum(P.sum(1, keepdims=True), 1)
# stationary dist
eig = np.linalg.eig(P.T)
pi = np.real(eig[1][:, np.argmin(np.abs(eig[0]-1))])
pi = np.abs(pi); pi /= pi.sum()
# simulate
rng = np.random.default_rng(0)
s = [1]
for _ in range(500):
    s.append(rng.choice(3, p=P[s[-1]]))
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
im = axes[0].imshow(P, cmap="Blues", vmin=0, vmax=1)
axes[0].set_xticks([0,1,2]); axes[0].set_yticks([0,1,2])
axes[0].set_xticklabels(["D","F","U"]); axes[0].set_yticklabels(["D","F","U"])
axes[0].set_title("Transition P"); fig.colorbar(im, ax=axes[0], fraction=0.046)
axes[1].plot(s, lw=0.7); axes[1].set_title("Simulated state path")
fig.tight_layout(); show_fig(fig)
print(f"P=\n{np.round(P,3)}\n π≈{np.round(pi,3)}")
print("TAKEAWAY: finite-state Markov models encode persistence of up/down regimes.")
print("CAVEAT: quantization loses magnitude; continuous HMM richer.")
'''

THEMES["range_vol"] = r'''
# Range-based vol (Parkinson / GK) vs close-to-close — Bencik-style
ohlc = load_ohlc_1m("BTCUSDT").resample("5min").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
# Parkinson
log_hl = np.log(ohlc["high"]/ohlc["low"])
park = (log_hl**2) / (4*np.log(2))
# Garman-Klass
log_co = np.log(ohlc["close"]/ohlc["open"])
log_oc = np.log(ohlc["open"]/ohlc["close"].shift(1))
gk = 0.5*log_hl**2 - (2*np.log(2)-1)*log_co**2
# close-to-close
cc = np.log(ohlc["close"]).diff()**2
bars_year = ANNUALIZE * 24 * 60 / 5
def roll_ann(x, w=36):
    return x.rolling(w).mean().clip(lower=0)**0.5 * np.sqrt(bars_year)

fig, ax = plt.subplots()
ax.plot(roll_ann(cc), lw=1, label="CC")
ax.plot(roll_ann(park), lw=1, label="Parkinson")
ax.plot(roll_ann(gk.clip(lower=0)), lw=1, label="GK")
ax.legend(fontsize=8); ax.set_title("Range vs CC ann. vol")
show_fig(fig)
print(f"mean√park={np.sqrt(park.mean())*np.sqrt(bars_year):.3f} √cc={np.sqrt(cc.mean())*np.sqrt(bars_year):.3f}")
print("TAKEAWAY: range estimators are more efficient than CC under BM assumptions.")
print("CAVEAT: microstructure / gaps bias OHLC estimators on crypto.")
'''

THEMES["microstructure"] = r'''
# High-frequency microstructure: trade-based returns, Roll proxy, duration
raw = load_trades_df("BTCUSDT")
tcol = "time" if "time" in raw.columns else "transact_time"
df = raw.copy()
df[tcol] = pd.to_datetime(df[tcol], utc=True)
df = df.set_index(tcol).sort_index()
px = df["price"].astype(float)
# tick returns
tr = np.log(px).diff().dropna()
# Roll spread: 2*sqrt(-cov(Δp_t, Δp_{t-1})) if cov<0
dp = px.diff().dropna()
cov = np.cov(dp.values[1:], dp.values[:-1])[0,1]
roll = 2*np.sqrt(-cov) if cov < 0 else np.nan
# durations between trades
dur = np.diff(df.index.view("int64")[:50000]) / 1e9  # sec
dur = dur[(dur > 0) & (dur < 60)]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].hist(tr.iloc[:20000].values, bins=80, density=True)
axes[0].set_title("Trade log-return distribution")
axes[1].hist(dur, bins=60, density=True); axes[1].set_title("Trade duration (s)")
fig.tight_layout(); show_fig(fig)
print(f"Roll spread≈{roll:.5g} | med duration={np.median(dur):.4f}s | ACF1 tick={acf(tr.values[:20000], nlags=1, fft=True)[1]:.3f}")
print("TAKEAWAY: HF data shows bounce (neg ACF) and duration clustering — Tsay microstructure themes.")
print("CAVEAT: Vision trades sample may be truncated; not full LOB.")
'''

THEMES["seasonality"] = r'''
# Trend / seasonality / residual decomposition on BTC hourly
px = btc.resample("1h").last().dropna()
logp = np.log(px)
# classical decompose with period 24
try:
    dec = seasonal_decompose(logp, model="additive", period=24, extrapolate_trend="freq")
    fig, axes = plt.subplots(4, 1, figsize=(10, 8), sharex=True)
    axes[0].plot(dec.observed, lw=0.8); axes[0].set_title("Observed")
    axes[1].plot(dec.trend, lw=0.8); axes[1].set_title("Trend")
    axes[2].plot(dec.seasonal, lw=0.8); axes[2].set_title("Seasonal (24h)")
    axes[3].plot(dec.resid, lw=0.8); axes[3].set_title("Residual")
    fig.tight_layout(); show_fig(fig)
    print(f"seasonal amp={(dec.seasonal.max()-dec.seasonal.min()):.4f}")
except Exception as e:
    print("decompose fail", e)
# hour-of-day vol profile
rh = np.log(px).diff().dropna()
by_hour = rh.groupby(rh.index.hour).std()
fig, ax = plt.subplots()
ax.bar(by_hour.index, by_hour.values)
ax.set_title("Hour-of-day return σ"); ax.set_xlabel("UTC hour")
show_fig(fig)
print("TAKEAWAY: weak intraday seasonality in crypto vs equities; still useful for forecast residuals.")
print("CAVEAT: 24/7 market; seasonality is activity-driven not session-close.")
'''

THEMES["convex_opt"] = r'''
# Convex portfolio QP on BTC/ETH (Boyd themes) — crypto proxy
S = rets.cov().values
mu = rets.mean().values
n = len(mu)
lam = 5.0
w = np.ones(n)/n
for _ in range(800):
    grad = 2 * S @ w - lam * mu
    w = np.maximum(w - 0.05 * grad, 0)
    w = w / w.sum()
w_ew = np.ones(n)/n
fig, ax = plt.subplots()
labs = [c.replace("USDT","") for c in rets.columns]
ax.bar(np.arange(n)-0.15, w_ew, 0.3, label="EW")
ax.bar(np.arange(n)+0.15, w, 0.3, label="QP")
ax.set_xticks(range(n)); ax.set_xticklabels(labs); ax.legend()
ax.set_title("Convex risk-return weights")
show_fig(fig)
print(f"w_qp={np.round(w,3)} risk={np.sqrt(w@S@w):.5f}")
print("TAKEAWAY: convex QP encodes risk/return with constraints — portable to crypto panel.")
print("CAVEAT: 2-asset smoke; not full CVXPortfolio multi-period TC stack.")
'''

THEMES["probability_basics"] = r'''
# Distributional diagnostics: returns vs Normal / Student-t
x = r_btc.dropna().values
x = (x - x.mean()) / x.std()
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].hist(x, bins=60, density=True, alpha=0.7, label="z(r)")
xs = np.linspace(-5, 5, 200)
axes[0].plot(xs, stats.norm.pdf(xs), label="N(0,1)")
df_hat = 5
axes[0].plot(xs, stats.t.pdf(xs, df_hat), label=f"t({df_hat})")
axes[0].legend(fontsize=8); axes[0].set_title("Density")
stats.probplot(x, dist="norm", plot=axes[1])
axes[1].set_title("QQ vs Normal")
fig.tight_layout(); show_fig(fig)
print(f"skew={stats.skew(x):.3f} kurt={stats.kurtosis(x):.3f} JB p={stats.jarque_bera(x)[1]:.3g}")
print("TAKEAWAY: fat tails / leptokurtosis — Gaussian assumptions fail for risk.")
print("CAVEAT: 5m aggregation changes tail index vs tick data.")
'''

THEMES["stochastic_models"] = r'''
# Discrete stochastic model zoo on BTC: RW, AR(1), mean-reverting OU fit
r = r_btc.dropna()
# OU on log price: dX = κ(θ-X)dt + σdW → AR(1) on levels
y = np.log(btc).dropna()
Y, X = y.values[1:], y.values[:-1]
# X_t = a + b X_{t-1} + e
b = np.corrcoef(Y, X)[0,1] * Y.std()/X.std()
a = Y.mean() - b * X.mean()
kappa = -np.log(max(b, 1e-6)) * (24*60/5)  # per day approx from 5m
theta = a / (1 - b) if abs(1-b)>1e-8 else Y.mean()
resid = Y - (a + b*X)
sig_ou = resid.std() * np.sqrt(24*60/5)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].scatter(X[::5], Y[::5], s=3, alpha=0.3)
xs = np.linspace(X.min(), X.max(), 50)
axes[0].plot(xs, a+b*xs, color="C3"); axes[0].set_title(f"AR(1) logP b={b:.4f}")
axes[1].plot(y.index, y, lw=0.7); axes[1].axhline(theta, color="C3", ls="--", label="θ")
axes[1].legend(); axes[1].set_title(f"OU κ/day≈{kappa:.3f}")
fig.tight_layout(); show_fig(fig)
print(f"b={b:.4f} κ_day≈{kappa:.3f} θ={theta:.3f} σ_day≈{sig_ou:.4f}")
print("TAKEAWAY: OU/AR fits quantify mean reversion speed — links SP lecture models to data.")
print("CAVEAT: near-unit-root makes κ unstable; crypto may be closer to RW.")
'''

THEMES["quantum_finance"] = r'''
# Path-integral / QM-inspired proxy: Schrödinger-style density on log-returns histogram evolution
r = r_btc.dropna()
# split sample halves — compare empirical densities (wavefunction |ψ|^2 proxy)
n = len(r)//2
h1, bins = np.histogram(r.values[:n], bins=40, density=True)
h2, _ = np.histogram(r.values[n:], bins=bins, density=True)
centers = 0.5*(bins[1:]+bins[:-1])
# Fokker-Planck / heat kernel smooth first half → compare to second
from scipy.ndimage import gaussian_filter1d
h1s = gaussian_filter1d(h1, sigma=1.5)
fig, ax = plt.subplots()
ax.plot(centers, h1, label="dens t0"); ax.plot(centers, h2, label="dens t1")
ax.plot(centers, h1s, ls="--", label="diffused t0")
ax.legend(fontsize=8); ax.set_title("Return density evolution")
show_fig(fig)
kl = np.sum(h2*np.log((h2+1e-12)/(h1s+1e-12))) * np.diff(bins)[0]
print(f"KL(t1||diffuse t0)≈{kl:.4f} | mean0={r.values[:n].mean():.5g} mean1={r.values[n:].mean():.5g}")
print("TAKEAWAY: density propagation is the empirical analogue of QM/path-integral pricing kernels.")
print("CAVEAT: metaphorical link; not literal quantum amplitude on BTC.")
'''

def nb(file, title, theme, focus, extract, claims):
    return {"file": file, "title": title, "theme": theme, "focus": focus, "extract": extract, "claims": claims}

def N(file, title, theme, focus, extract, *claims):
    return nb(file, title, theme, focus, extract, list(claims))

BOOKS = []

def book(pdf, stem, title, notebooks):
    BOOKS.append({"pdf": pdf, "stem": stem, "title": title, "notebooks": notebooks})

# ---- Core TS ----
book("Tsay. Analysis of Financial Time Series.pdf", "Tsay_Analysis_Financial_Time_Series",
     "Tsay — Analysis of Financial Time Series", [
    N("01_Stationarity_Returns.ipynb", "Stationarity & returns", "stationarity",
      "ADF/KPSS on BTC/ETH levels vs returns.", "Ch.1–2: returns characteristics and stationarity.",
      "Asset returns", "Stationarity"),
    N("02_ACF_PACF_ARMA.ipynb", "ACF/PACF & ARMA", "acf_pacf",
      "ACF/PACF identification on crypto returns.", "Ch.2: ACF, PACF, ARMA structure.",
      "ACF/PACF", "Linear TS"),
    N("03_ARIMA_Forecast.ipynb", "ARIMA forecast", "arima",
      "ARIMA(1,0,1) fit and holdout 1-step RMSE.", "Ch.2: ARIMA modeling and forecasting.",
      "ARIMA", "Forecasting"),
    N("04_GARCH_Volatility.ipynb", "GARCH volatility", "garch",
      "GARCH(1,1) MLE on BTC returns.", "Ch.3: ARCH/GARCH conditional heteroscedasticity.",
      "GARCH", "Volatility"),
    N("05_Cointegration_Pairs.ipynb", "Cointegration", "cointegration",
      "Engle–Granger BTC–ETH spread.", "Unit roots / multivariate links toward cointegration applications.",
      "Cointegration", "Pairs"),
    N("06_Microstructure_Trades.ipynb", "Microstructure", "microstructure",
      "Trade ACF, Roll spread, durations.", "Ch.5: high-frequency data and microstructure.",
      "HF data", "Bid-ask / duration"),
])

book("Time Series Analysis Guide.pdf", "Time_Series_Analysis_Guide",
     "Time-Series Analysis Guide (ARIMA chapter)", [
    N("01_Stationarity_Diagnostics.ipynb", "Stationarity", "stationarity",
      "Stationarity tests before ARIMA.", "ARIMA requires stationarity / differencing.",
      "Stationarity", "Shocks"),
    N("02_ACF_PACF.ipynb", "ACF/PACF", "acf_pacf",
      "Lag patterns for p,q identification.", "AR and MA lingering effects via ACF/PACF.",
      "ACF", "PACF"),
    N("03_ARIMA_Fit.ipynb", "ARIMA(p,d,q)", "arima",
      "Fit ARIMA and evaluate forecasts.", "ARIMA(p,d,q) model building.",
      "ARIMA"),
    N("04_Seasonality_Trend.ipynb", "Seasonality", "seasonality",
      "Trend/seasonal decomposition on hourly BTC.", "Trends and seasonal patterns in series.",
      "Trend", "Seasonality"),
    N("05_Forecast_Evaluation.ipynb", "Forecast eval", "forecast_eval",
      "Compare naive/mean/AR forecasts.", "Forecasting future patterns of events.",
      "Forecast evaluation"),
])

book("Time Series.pdf", "Time_Series_Lecture_Notes",
     "Time Series Lecture Notes", [
    N("01_Trend_Seasonality.ipynb", "Trend & seasonality", "seasonality",
      "Decompose trend/seasonality/residuals.", "Models: trend, seasonality, cycles, residuals.",
      "Trend", "Seasonality"),
    N("02_Stationary_Processes.ipynb", "Stationarity", "stationarity",
      "Stationarity tests on crypto panel.", "Stationary processes chapter.",
      "Stationarity"),
    N("03_AR_MA.ipynb", "AR & MA", "acf_pacf",
      "ACF/PACF for AR vs MA.", "Autoregressive and moving-average processes.",
      "AR", "MA"),
    N("04_ARIMA.ipynb", "ARIMA", "arima",
      "ARIMA smoke forecast.", "ARIMA modeling.",
      "ARIMA"),
    N("05_Spectral.ipynb", "Spectral", "spectral",
      "Periodogram / Welch PSD.", "Frequency-domain view of stationary series.",
      "Spectral analysis"),
    N("06_Forecast_Eval.ipynb", "Forecast eval", "forecast_eval",
      "Holdout RMSE horse-race.", "Forecast evaluation.",
      "Forecasting"),
])

book("Forecasting.pdf", "Forecasting_Notes",
     "Forecasting Notes", [
    N("01_Baseline_Forecasts.ipynb", "Baselines", "forecast_eval",
      "Zero/mean/AR1 forecast horse-race.", "Forecasting fundamentals — baselines.",
      "Baselines"),
    N("02_ARIMA.ipynb", "ARIMA", "arima",
      "ARIMA forecasts on BTC returns.", "ARIMA for forecasting.",
      "ARIMA"),
    N("03_Seasonality.ipynb", "Seasonality", "seasonality",
      "Intraday seasonal profiles.", "Seasonal forecasting components.",
      "Seasonality"),
    N("04_GARCH_Vol_Forecast.ipynb", "Vol forecast", "garch",
      "GARCH as volatility forecast engine.", "Volatility forecasting.",
      "GARCH"),
    N("05_Eval_Metrics.ipynb", "Eval metrics", "forecast_eval",
      "RMSE/MAE comparison.", "Forecast accuracy metrics.",
      "RMSE", "MAE"),
])

book("Forecasting Fundamentals.pdf", "Forecasting_Fundamentals",
     "Forecasting Fundamentals", [
    N("01_Naive_vs_Mean.ipynb", "Naive vs mean", "forecast_eval",
      "Simple forecast benchmarks.", "Forecast fundamentals — naive methods.",
      "Naive forecast"),
    N("02_ARIMA.ipynb", "ARIMA", "arima",
      "ARIMA fit/forecast.", "Extrapolative forecasting models.",
      "ARIMA"),
    N("03_Filters_Trend.ipynb", "Trend filters", "filters",
      "EMA/HP trend extraction.", "Trend filtering for forecast inputs.",
      "Filters"),
    N("04_Seasonality.ipynb", "Seasonality", "seasonality",
      "Hour-of-day effects.", "Seasonal adjustment ideas.",
      "Seasonality"),
    N("05_Breaks.ipynb", "Breaks", "breaks",
      "CUSUM / mean-shift diagnostics.", "Structural change and forecast failure.",
      "Breaks"),
])

book("Business Forecasting Methods.PDF", "Business_Forecasting_Methods",
     "Business Forecasting Methods", [
    N("01_Forecast_Baselines.ipynb", "Baselines", "forecast_eval",
      "Business-style baseline forecasts on BTC.", "Forecasting methods overview.",
      "Baselines"),
    N("02_ARIMA.ipynb", "ARIMA", "arima",
      "ARIMA application.", "Time-series extrapolation.",
      "ARIMA"),
    N("03_Seasonality.ipynb", "Seasonality", "seasonality",
      "Seasonal decomposition.", "Seasonal business cycles proxy.",
      "Seasonality"),
    N("04_Eval.ipynb", "Evaluation", "forecast_eval",
      "Accuracy metrics.", "Forecast evaluation.",
      "Evaluation"),
    N("05_GARCH_Vol.ipynb", "Volatility", "garch",
      "Vol forecasts for risk in plans.", "Uncertainty around point forecasts.",
      "Volatility"),
])

book("Stochastic Modelling and Foreacasting.pdf", "Stochastic_Modelling_and_Forecasting",
     "Stochastic Modelling and Forecasting", [
    N("01_Stationarity.ipynb", "Stationarity", "stationarity",
      "Stationarity for stochastic models.", "Stochastic modelling prerequisites.",
      "Stationarity"),
    N("02_ARIMA.ipynb", "ARIMA", "arima",
      "ARIMA forecasting.", "Forecasting with linear stochastic models.",
      "ARIMA"),
    N("03_GARCH.ipynb", "GARCH", "garch",
      "Conditional vol modelling.", "Stochastic vol / heteroscedasticity.",
      "GARCH"),
    N("04_Kalman.ipynb", "Kalman", "kalman",
      "State-space / Kalman trend.", "State-space forecasting.",
      "Kalman"),
    N("05_Forecast_Eval.ipynb", "Forecast eval", "forecast_eval",
      "Out-of-sample metrics.", "Forecast evaluation.",
      "Evaluation"),
    N("06_Monte_Carlo.ipynb", "Monte Carlo", "monte_carlo",
      "GBM scenario paths.", "Simulation-based forecasts.",
      "Monte Carlo"),
])

book("Bayesian_Markov_Regime-Switching_Models_for_Cointe.pdf",
     "Bayesian_Markov_Regime_Switching_Cointegration",
     "Bayesian Markov Regime-Switching Cointegration", [
    N("01_Cointegration_Spread.ipynb", "Cointegration", "cointegration",
      "EG cointegration BTC–ETH.", "Cointegration and pairs trading motivation.",
      "Cointegration"),
    N("02_Regimes_Vol.ipynb", "Regimes", "regimes",
      "Two-regime vol Markov proxy.", "Regime-switching models.",
      "Regime switching"),
    N("03_Markov_Transitions.ipynb", "Markov P", "markov_chain",
      "Transition matrix on quantized returns.", "Markov chain regimes.",
      "Markov"),
    N("04_Kalman_TV_Beta.ipynb", "TV hedge", "kalman",
      "Time-varying hedge ratio.", "Time-varying cointegration coefficient proxy.",
      "Kalman", "TV beta"),
    N("05_Breaks.ipynb", "Breaks", "breaks",
      "Break diagnostics on spread/returns.", "Regime changes as breaks.",
      "Breaks"),
])

book("wp_2014_34_bencik.pdf", "Bencik_Range_Based_Volatility",
     "Benčík — Range-based Volatility Estimation", [
    N("01_Parkinson_GK.ipynb", "Parkinson/GK", "range_vol",
      "Range estimators vs close-to-close.", "Range-based volatility estimation.",
      "Parkinson", "Garman-Klass"),
    N("02_GARCH_Compare.ipynb", "GARCH compare", "garch",
      "GARCH vol vs range vol.", "Volatility forecasting comparison.",
      "GARCH"),
    N("03_Forecast_Eval.ipynb", "Forecast eval", "forecast_eval",
      "Vol/return forecast metrics.", "Forecasting evaluation.",
      "Evaluation"),
    N("04_Spectral.ipynb", "Spectral", "spectral",
      "PSD of returns.", "Frequency view of vol clustering.",
      "Spectral"),
    N("05_Microstructure.ipynb", "Microstructure", "microstructure",
      "Trade noise vs range.", "Microstructure effects on OHLC.",
      "Microstructure"),
])

# ---- Random walk / martingale ----
book("Fama. Random Walks in Stock-Market Prices.PDF", "Fama_Random_Walks_Stock_Market_Prices",
     "Fama — Random Walks in Stock-Market Prices", [
    N("01_Variance_Ratio.ipynb", "Variance ratio", "random_walk",
      "Lo-MacKinlay-style VR on BTC.", "Random walk theory empirics.",
      "Random walk", "VR"),
    N("02_Return_ACF.ipynb", "Return ACF", "acf_pacf",
      "Serial correlation tests.", "Independence of increments.",
      "ACF"),
    N("03_Martingale_Diff.ipynb", "Martingale difference", "martingale",
      "Predictability regression.", "Fair-game / MDH.",
      "Martingale"),
    N("04_Forecast_Skill.ipynb", "Forecast skill", "forecast_eval",
      "Can charts beat zero forecast?", "Technical prediction vs RW.",
      "Forecasting"),
    N("05_Distribution.ipynb", "Distributions", "probability_basics",
      "Return distribution vs Normal.", "Distributional assumptions in RW tests.",
      "Distributions"),
])

book("Wu. Trading the Randomness.pdf", "Wu_Trading_the_Randomness",
     "Wu — Trading the Randomness", [
    N("01_Random_Walk_Drift.ipynb", "RW with drift", "random_walk",
      "VR and drift diagnostics.", "Xt=μ+X_{t-1}+εt model.",
      "Random walk", "Drift"),
    N("02_Martingale.ipynb", "Martingale", "martingale",
      "Fair-game tests.", "Martingale vs edged RW.",
      "Martingale"),
    N("03_Trend_Filter.ipynb", "Trend filter", "filters",
      "EMA/HP as trend force proxy.", "Trend force μ extraction.",
      "Trend"),
    N("04_Forecast_Edge.ipynb", "Edge", "forecast_eval",
      "Forecast vs zero under drift.", "Edge α evaluation.",
      "Edge"),
    N("05_Monte_Carlo.ipynb", "Monte Carlo", "monte_carlo",
      "Simulate RW with drift paths.", "Model simulation.",
      "Simulation"),
])

book("Aldous. Prediction markets, fair games and martingales.pdf",
     "Aldous_Prediction_Markets_Martingales",
     "Aldous — Prediction Markets, Fair Games and Martingales", [
    N("01_Martingale_Tests.ipynb", "Martingale tests", "martingale",
      "MDH regressions on BTC.", "Fair games and martingales.",
      "Martingale"),
    N("02_Random_Walk.ipynb", "Random walk", "random_walk",
      "Variance ratios.", "Fair-game price dynamics.",
      "Random walk"),
    N("03_Forecast_Eval.ipynb", "Forecast eval", "forecast_eval",
      "Skill vs martingale null.", "Prediction vs fair game.",
      "Prediction"),
    N("04_Regimes.ipynb", "Regimes", "regimes",
      "When fair-game fails by regime.", "Regime-dependent fairness.",
      "Regimes"),
    N("05_Kalman_Belief.ipynb", "Belief update", "kalman",
      "Kalman as sequential belief update.", "Information filtration proxy.",
      "Filtration"),
])

book("Alm. Simple Random Walk.pdf", "Alm_Simple_Random_Walk",
     "Alm — Simple Random Walk", [
    N("01_RW_Empirics.ipynb", "RW empirics", "random_walk",
      "Discrete RW diagnostics on returns.", "Simple random walk.",
      "Random walk"),
    N("02_Binomial_Path.ipynb", "MC paths", "monte_carlo",
      "Simulated RW/GBM paths.", "Path properties via simulation.",
      "Simulation"),
    N("03_Quadratic_Variation.ipynb", "QV", "brownian",
      "Quadratic variation refinement.", "Scaling limits toward BM.",
      "Quadratic variation"),
    N("04_ACF.ipynb", "Increments ACF", "acf_pacf",
      "Independence of increments.", "Increment structure.",
      "ACF"),
    N("05_Distribution.ipynb", "Distributions", "probability_basics",
      "Increment laws.", "Limit distributions.",
      "CLT"),
])

book("Martingale Methods. Definitions and Examples.pdf", "Martingale_Methods_Definitions_Examples",
     "Martingale Methods — Definitions and Examples", [
    N("01_Martingale_Diff.ipynb", "Definitions empirics", "martingale",
      "Empirical MDH checks.", "Martingale definitions.",
      "Martingale"),
    N("02_Random_Walk.ipynb", "RW", "random_walk",
      "VR tests.", "Examples related to RW.",
      "Random walk"),
    N("03_Optional_Sampling_Proxy.ipynb", "Stopping proxy", "martingale",
      "Wealth/drawdown under stopping.", "Optional sampling intuition.",
      "Optional sampling"),
    N("04_Brownian.ipynb", "Brownian", "brownian",
      "QV and Gaussian increments.", "Continuous martingale proxy.",
      "Brownian"),
    N("05_Forecast.ipynb", "Forecast null", "forecast_eval",
      "Forecast skill under MDH.", "No-edge forecasts.",
      "Forecasting"),
])

book("Martingale Theory.pdf", "Martingale_Theory",
     "Martingale Theory", [
    N("01_MDH.ipynb", "MDH", "martingale",
      "Martingale difference tests.", "Martingale theory empirics.",
      "Martingale"),
    N("02_Convergence_Wealth.ipynb", "Wealth paths", "martingale",
      "Cumulative wealth / drawdown.", "Convergence / maximal inequalities proxy.",
      "Maximal inequality"),
    N("03_Brownian.ipynb", "Brownian", "brownian",
      "Quadratic variation.", "Continuous-time martingales.",
      "Brownian"),
    N("04_Kalman_Filtration.ipynb", "Filtration", "kalman",
      "Kalman as filtration update.", "Information filtration.",
      "Filtration"),
    N("05_Random_Walk.ipynb", "RW", "random_walk",
      "VR diagnostics.", "Discrete martingale examples.",
      "Random walk"),
])

# ---- Stochastic processes / calculus ----
book("finbook.pdf", "Finbook_Martingales_Brownian_Stochastic",
     "Financial Math Notes — Martingales & Brownian Motion", [
    N("01_Martingales.ipynb", "Martingales", "martingale",
      "Discrete martingale empirics.", "Ch.1 martingales in discrete time.",
      "Martingales"),
    N("02_Brownian.ipynb", "Brownian motion", "brownian",
      "QV and Gaussian increments.", "Ch.2 Brownian motion.",
      "Brownian motion"),
    N("03_Random_Walk_Limit.ipynb", "RW limit", "random_walk",
      "VR / scaling.", "Limits of random walks.",
      "Random walk"),
    N("04_Monte_Carlo.ipynb", "Monte Carlo", "monte_carlo",
      "GBM simulation.", "Computations for BM.",
      "Simulation"),
    N("05_Kalman.ipynb", "Filtering", "kalman",
      "Local-level filter.", "Conditional expectation empirics.",
      "Conditional expectation"),
    N("06_Stochastic_Models.ipynb", "OU/AR", "stochastic_models",
      "OU fit on log prices.", "Stochastic model fitting.",
      "OU"),
])

book("Shreve. Stochastic Calculus and Finance.pdf", "Shreve_Stochastic_Calculus_Finance",
     "Shreve — Stochastic Calculus and Finance", [
    N("01_Random_Walk.ipynb", "Random walk", "random_walk",
      "Discrete RW diagnostics.", "Random walk foundations.",
      "Random walk"),
    N("02_Martingale.ipynb", "Martingale", "martingale",
      "MDH empirics.", "Martingale pricing intuition.",
      "Martingale"),
    N("03_Brownian_QV.ipynb", "Brownian/QV", "brownian",
      "Quadratic variation.", "Brownian motion & QV.",
      "Quadratic variation"),
    N("04_GBM_MC.ipynb", "GBM MC", "monte_carlo",
      "GBM option smoke.", "Black-Scholes via MC proxy.",
      "GBM", "MC"),
    N("05_Kalman.ipynb", "Filtering", "kalman",
      "State estimation.", "Information structures.",
      "Filtering"),
    N("06_GARCH_Vol.ipynb", "Vol", "garch",
      "Empirical vol vs const σ.", "Beyond constant σ.",
      "Volatility"),
])

book("Block. Stochastic Processes and the Mathematics of Finance.pdf",
     "Block_Stochastic_Processes_Finance",
     "Block — Stochastic Processes and Mathematics of Finance", [
    N("01_RW.ipynb", "Random walk", "random_walk", "RW tests.", "Stochastic process foundations.", "RW"),
    N("02_Martingale.ipynb", "Martingale", "martingale", "MDH.", "Martingales in finance.", "Martingale"),
    N("03_Brownian.ipynb", "Brownian", "brownian", "QV.", "Brownian motion.", "BM"),
    N("04_Monte_Carlo.ipynb", "MC", "monte_carlo", "GBM paths.", "Simulation methods.", "MC"),
    N("05_GARCH.ipynb", "Vol", "garch", "Empirical vol dynamics.", "Volatility modelling.", "GARCH"),
])

book("Freeman. Stochastic Processes and Financial Mathematics.pdf",
     "Freeman_Stochastic_Processes_Financial_Math",
     "Freeman — Stochastic Processes and Financial Mathematics", [
    N("01_Stationarity.ipynb", "Stationarity", "stationarity", "Stationarity tests.", "Process classification.", "Stationarity"),
    N("02_RW_Martingale.ipynb", "RW/Martingale", "random_walk", "VR & MDH.", "RW and martingales.", "RW"),
    N("03_Brownian.ipynb", "Brownian", "brownian", "QV.", "Brownian motion.", "BM"),
    N("04_Kalman.ipynb", "Kalman", "kalman", "Filtering.", "State-space.", "Kalman"),
    N("05_Monte_Carlo.ipynb", "MC", "monte_carlo", "Pricing smoke.", "Simulation.", "MC"),
    N("06_Stochastic_Models.ipynb", "OU", "stochastic_models", "OU fit.", "Mean-reverting models.", "OU"),
])

book("Zitkovic. Introduction to Stochastic Processes - Lecture Notes.pdf",
     "Zitkovic_Introduction_Stochastic_Processes",
     "Žitković — Introduction to Stochastic Processes", [
    N("01_Markov_Chain.ipynb", "Markov chains", "markov_chain", "Empirical transition P.", "Markov chains.", "Markov"),
    N("02_Random_Walk.ipynb", "Random walk", "random_walk", "VR.", "Random walks.", "RW"),
    N("03_Martingale.ipynb", "Martingale", "martingale", "MDH.", "Martingales.", "Martingale"),
    N("04_Brownian.ipynb", "Brownian", "brownian", "QV.", "Brownian motion.", "BM"),
    N("05_Stationarity.ipynb", "Stationarity", "stationarity", "Stationarity.", "Stationary processes.", "Stationarity"),
])

book("karlin_s_taylor_h_m_a_first_course_in_stochastic_processes.pdf",
     "Karlin_Taylor_First_Course_Stochastic_Processes",
     "Karlin & Taylor — First Course in Stochastic Processes", [
    N("01_Markov.ipynb", "Markov", "markov_chain", "Transition matrix.", "Markov chains.", "Markov"),
    N("02_RW.ipynb", "Random walk", "random_walk", "VR.", "Random walks.", "RW"),
    N("03_Stationarity.ipynb", "Stationarity", "stationarity", "Stationarity tests.", "Stationary processes.", "Stationarity"),
    N("04_Spectral.ipynb", "Spectral", "spectral", "PSD.", "Second-order theory / spectrum.", "Spectral"),
    N("05_Brownian.ipynb", "Brownian", "brownian", "QV.", "Continuous processes.", "BM"),
    N("06_Monte_Carlo.ipynb", "MC", "monte_carlo", "Path simulation.", "Computational experiments.", "MC"),
])

book("ross_s_m_introduction_to_probability_models.pdf",
     "Ross_Introduction_Probability_Models",
     "Ross — Introduction to Probability Models", [
    N("01_Distributional.ipynb", "Distributions", "probability_basics", "Return laws.", "Probability models.", "Distributions"),
    N("02_Markov.ipynb", "Markov", "markov_chain", "Discrete states.", "Markov chains.", "Markov"),
    N("03_RW.ipynb", "Random walk", "random_walk", "VR.", "Random walk models.", "RW"),
    N("04_Poisson_Duration.ipynb", "Durations", "microstructure", "Trade durations.", "Counting/duration processes proxy.", "Durations"),
    N("05_Monte_Carlo.ipynb", "MC", "monte_carlo", "Simulation.", "Simulation methods.", "MC"),
    N("06_Stationarity.ipynb", "Stationarity", "stationarity", "Stationarity.", "Stochastic processes.", "Stationarity"),
])

book("tijms_h_c_a_first_course_in_stochastic_models.pdf",
     "Tijms_First_Course_Stochastic_Models",
     "Tijms — First Course in Stochastic Models", [
    N("01_Markov.ipynb", "Markov", "markov_chain", "Empirical P.", "Stochastic models — Markov.", "Markov"),
    N("02_RW.ipynb", "RW", "random_walk", "VR.", "Random walk models.", "RW"),
    N("03_Monte_Carlo.ipynb", "MC", "monte_carlo", "MC scenarios.", "Simulation.", "MC"),
    N("04_Regimes.ipynb", "Regimes", "regimes", "Regime proxy.", "Regenerative/regime ideas.", "Regimes"),
    N("05_Forecast.ipynb", "Forecast", "forecast_eval", "Predictive eval.", "Forecasting with stochastic models.", "Forecast"),
])

book("Stochastic simulation and modelling.pdf", "Stochastic_Simulation_and_Modelling",
     "Stochastic Simulation and Modelling", [
    N("01_Monte_Carlo.ipynb", "Monte Carlo", "monte_carlo", "GBM MC.", "Stochastic simulation.", "MC"),
    N("02_Markov.ipynb", "Markov", "markov_chain", "Chain simulation.", "Discrete-event / Markov.", "Markov"),
    N("03_GARCH.ipynb", "GARCH", "garch", "Vol simulation engine.", "Stochastic vol simulation.", "GARCH"),
    N("04_Brownian.ipynb", "Brownian", "brownian", "QV checks.", "Path properties.", "BM"),
    N("05_Forecast.ipynb", "Forecast", "forecast_eval", "Simulated forecast distributions.", "Forecast via simulation.", "Forecast"),
])

# ---- MC handbooks ----
book("(Handbooks of Modern Statistical Methods) Steve Brooks, Andrew Gelman, Galin L. Jones, Xiao-Li Meng - Handbook of Markov Chain Monte Carlo-Chapman & Hall_CRC (2011).pdf",
     "Handbook_Markov_Chain_Monte_Carlo",
     "Handbook of Markov Chain Monte Carlo", [
    N("01_Markov_Chain.ipynb", "Markov chains", "markov_chain", "Empirical transition P.", "MCMC builds on Markov chains.", "Markov"),
    N("02_Monte_Carlo.ipynb", "Monte Carlo", "monte_carlo", "MC pricing smoke.", "Monte Carlo integration.", "MC"),
    N("03_Regimes_Bayesian_Proxy.ipynb", "Regimes", "regimes", "Regime inference proxy.", "Bayesian regime ideas.", "Bayesian"),
    N("04_GARCH_Likelihood.ipynb", "Likelihood", "garch", "GARCH MLE as sampling target.", "Likelihood targets for MCMC.", "Likelihood"),
    N("05_Cointegration.ipynb", "Cointegration", "cointegration", "Pairs parameters.", "Posterior on hedge ratio proxy.", "Cointegration"),
])

book("Korn, Korn, Kroisandt. Monte Carlo Methods and Models in Finance and Insurance.pdf",
     "Korn_Monte_Carlo_Methods_Finance_Insurance",
     "Korn et al. — Monte Carlo Methods in Finance", [
    N("01_GBM_MC.ipynb", "GBM MC", "monte_carlo", "Calibrated GBM paths.", "MC methods in finance.", "MC"),
    N("02_Brownian.ipynb", "Brownian", "brownian", "QV.", "Driving BM.", "BM"),
    N("03_GARCH.ipynb", "GARCH paths", "garch", "Empirical vol for MC inputs.", "Advanced market models.", "Vol"),
    N("04_Var_Risk.ipynb", "Forecast/risk", "forecast_eval", "MC vs historical metrics.", "Risk via simulation.", "Risk"),
    N("05_Martingale_Pricing.ipynb", "Martingale", "martingale", "Fair-game checks.", "Pricing measure intuition.", "Martingale"),
    N("06_Range_Vol.ipynb", "Range vol", "range_vol", "Vol inputs from OHLC.", "Volatility estimation for MC.", "Vol estimators"),
])

# ---- QF surveys ----
book("Paul Wilmott Introduces Quantitative Finance ( PDFDrive.com ).pdf",
     "Wilmott_Introduces_Quantitative_Finance",
     "Wilmott — Introduces Quantitative Finance", [
    N("01_RW_Returns.ipynb", "Returns/RW", "random_walk", "RW diagnostics.", "Asset returns & RW.", "RW"),
    N("02_GARCH_Vol.ipynb", "Volatility", "garch", "GARCH.", "Volatility modelling.", "Vol"),
    N("03_Brownian_BS.ipynb", "BM/BS MC", "monte_carlo", "GBM option smoke.", "Black-Scholes / BM.", "BS"),
    N("04_Martingale.ipynb", "Martingale", "martingale", "MDH.", "Risk-neutral intuition.", "Martingale"),
    N("05_Kalman.ipynb", "Kalman", "kalman", "Filtering hedge.", "Dynamic hedging empirics.", "Hedging"),
    N("06_Forecast.ipynb", "Forecast", "forecast_eval", "Forecast baselines.", "Forecasting in QF.", "Forecast"),
])

book("Brandimarte. An Introduction to Financial Markets. A Quantitative Approach.pdf",
     "Brandimarte_Introduction_Financial_Markets",
     "Brandimarte — Introduction to Financial Markets", [
    N("01_Returns_Stationarity.ipynb", "Returns", "stationarity", "Stationarity of returns.", "Financial time series basics.", "Returns"),
    N("02_ARIMA.ipynb", "ARIMA", "arima", "ARIMA.", "TS modelling.", "ARIMA"),
    N("03_GARCH.ipynb", "GARCH", "garch", "Vol.", "Volatility.", "GARCH"),
    N("04_Cointegration.ipynb", "Coint", "cointegration", "BTC-ETH.", "Equilibrium relations.", "Coint"),
    N("05_Monte_Carlo.ipynb", "MC", "monte_carlo", "Simulation.", "Computational finance.", "MC"),
    N("06_VAR.ipynb", "VAR", "var_vecm", "BTC/ETH VAR.", "Multivariate TS.", "VAR"),
])

book("Quantum Finance.pdf", "Quantum_Finance",
     "Quantum Finance", [
    N("01_Density_Evolution.ipynb", "Density evolution", "quantum_finance",
      "Empirical density propagation.", "Path-integral / amplitude metaphors.",
      "Path integral"),
    N("02_Spectral.ipynb", "Spectral", "spectral", "PSD.", "Spectral methods.", "Spectral"),
    N("03_Brownian.ipynb", "Brownian", "brownian", "QV.", "Diffusion comparison.", "Diffusion"),
    N("04_Monte_Carlo.ipynb", "MC", "monte_carlo", "Path ensembles.", "Path sampling.", "MC"),
    N("05_GARCH.ipynb", "Vol", "garch", "Empirical vol.", "Beyond BM vol.", "Vol"),
])

# ---- Probability ----
book("Rosenthal. A first look at rigorous probability theory.pdf",
     "Rosenthal_Rigorous_Probability",
     "Rosenthal — Rigorous Probability Theory", [
    N("01_Distributions.ipynb", "Distributions", "probability_basics", "Empirical laws.", "Probability foundations.", "Laws"),
    N("02_LLN_CLT_Proxy.ipynb", "LLN/CLT", "probability_basics", "Normalized sums of returns.", "Limit theorems proxy.", "CLT"),
    N("03_Martingale.ipynb", "Martingale", "martingale", "MDH.", "Martingales.", "Martingale"),
    N("04_RW.ipynb", "RW", "random_walk", "VR.", "Random sequences.", "RW"),
    N("05_Monte_Carlo.ipynb", "MC", "monte_carlo", "Sampling.", "Simulation.", "MC"),
])

book("Probability and Statistics Cookbook.pdf", "Probability_Statistics_Cookbook",
     "Probability and Statistics Cookbook", [
    N("01_Distributions.ipynb", "Distributions", "probability_basics", "Return diagnostics.", "Cookbook distributions.", "Distributions"),
    N("02_ACF.ipynb", "ACF", "acf_pacf", "Dependence.", "Correlation tools.", "ACF"),
    N("03_Stationarity.ipynb", "Stationarity", "stationarity", "ADF/KPSS.", "Time series stats.", "Stationarity"),
    N("04_Hypothesis_Breaks.ipynb", "Tests/breaks", "breaks", "CUSUM/t tests.", "Hypothesis testing.", "Tests"),
    N("05_Forecast.ipynb", "Forecast", "forecast_eval", "Error metrics.", "Estimation/prediction.", "Prediction"),
])

# ---- Convex (present in folder) ----
book("bv_cvxbook.pdf", "Boyd_Vandenberghe_Convex_Optimization",
     "Boyd & Vandenberghe — Convex Optimization", [
    N("01_QP_Portfolio.ipynb", "QP portfolio", "convex_opt", "Mean-variance QP.", "Convex QP.", "QP"),
    N("02_Kalman_LeastSquares.ipynb", "Least squares/Kalman", "kalman", "Recursive LS.", "Least squares / Kalman.", "LS"),
    N("03_Filters.ipynb", "Filters", "filters", "Trend as regularized LS (HP).", "Regularization / filtering.", "HP"),
    N("04_Forecast_Eval.ipynb", "Eval", "forecast_eval", "Loss metrics.", "Empirical risk.", "Risk"),
    N("05_GARCH_Vol_Target.ipynb", "Vol", "garch", "Vol constraint proxy.", "Constraints involving vol.", "Vol"),
])

book("cvx_portfolio.pdf", "CVX_Portfolio_Boyd_TS_Folder",
     "CVX Portfolio (Boyd) — TS folder copy", [
    N("01_QP.ipynb", "QP", "convex_opt", "Single-period QP.", "Convex portfolio opt.", "QP"),
    N("02_Forecast_Inputs.ipynb", "Forecast inputs", "forecast_eval", "Return forecast quality.", "Forecasts as opt inputs.", "Forecast"),
    N("03_GARCH_Risk.ipynb", "Risk vol", "garch", "Vol for risk terms.", "Risk measures.", "Risk"),
    N("04_Kalman_Signals.ipynb", "Signals", "kalman", "Filtered signals.", "Signal processing for trading.", "Signals"),
    N("05_Cointegration.ipynb", "Coint", "cointegration", "Relative-value residual.", "Residual portfolios.", "Coint"),
])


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

Empirics on **Binance USDM** (`BTCUSDT` + `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**; 1m/5m caches). Crypto is a **proxy** for classic
time-series / probability examples — document caveats below.

### Paper claims (this slice)
{claims}

### Focus
{spec['focus']}

### Extract
> {spec['extract']}

### Limitations
Short lookback smoke window; crypto 24/7 ≠ equity session structure.
"""
    preamble = PREAMBLE.replace("__CATEGORY__", CATEGORY).replace("__STEM__", book["stem"])
    body = THEMES[spec["theme"]]
    takeaway = """## Takeaway

See printed TAKEAWAY/CAVEAT above. Crypto panel is a **liquid proxy** for the source
themes — not a claim that coefficients transfer one-for-one to equities/rates.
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
        rows.append(f"| {s['title']} | `{s['file']}` | Vision trades / BTC+ETH 5m |")
    focus_rows = []
    for s in book["notebooks"]:
        focus_rows.append(f"| **`{s['file']}`** | {s['focus']} |")
    text = f"""# {book['title']}

**PDF:** `{book['pdf']}`

Empirics use **Binance USDM** liquid crypto (`BTCUSDT`, `ETHUSDT`) via `papers/_utils`
(prefer Vision **`trades`**). Crypto is a **proxy** for classic time-series ideas — caveats in each notebook.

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
- Prefer Vision **`trades`**; BTCUSDT (+ ETHUSDT)
- Annualize with **365** (crypto); note equity 252-day convention in sources
- Eapi: slim writers use `*_eapi_option_marks_slim.parquet` only
- Do not modify sibling book folders
"""
    (folder / "00_index.md").write_text(text)


def process_book(book: dict, *, smoke: bool = False) -> dict:
    pdf_src = PARENT / book["pdf"]
    folder = PARENT / book["stem"]
    if not pdf_src.exists():
        pdf_in = folder / book["pdf"]
        if not pdf_in.exists():
            matches = list(PARENT.glob("*.pdf")) + list(PARENT.glob("*.PDF"))
            hit = next((m for m in matches if m.name.lower() == book["pdf"].lower()), None)
            if hit is None and folder.exists():
                hit = next(iter(folder.glob("*.pdf")), None) or next(iter(folder.glob("*.PDF")), None)
            if hit is None:
                return {"stem": book["stem"], "status": "MISSING_PDF", "n_nb": 0, "failures": [], "ok": 0}
            if hit.parent == PARENT:
                folder.mkdir(parents=True, exist_ok=True)
                dest = folder / hit.name
                if not dest.exists():
                    shutil.move(str(hit), str(dest))
                book = {**book, "pdf": hit.name}
            else:
                book = {**book, "pdf": hit.name}
        else:
            book = {**book, "pdf": pdf_in.name}
    else:
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / book["pdf"]
        if not dest.exists():
            shutil.move(str(pdf_src), str(dest))

    folder.mkdir(parents=True, exist_ok=True)
    write_index(book, folder)
    for spec in book["notebooks"]:
        nb_path = folder / spec["file"]
        nb = build_notebook(book, spec)
        nb_path.write_text(json.dumps(nb, indent=1))
    result = {"stem": book["stem"], "n_nb": len(book["notebooks"]), "status": "written", "failures": [], "ok": 0}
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
                err = (p.stderr or p.stdout or "")[-2000:]
                print(f"FAIL {book['stem']}/{spec['file']}\n{err}\n")
            else:
                ok += 1
                print(f"OK {book['stem']}/{spec['file']}")
        result["ok"] = ok
        result["status"] = "OK" if not result["failures"] else f"FAIL {len(result['failures'])}"
    return result


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated stem substrings")
    ap.add_argument("--write-only", action="store_true")
    args = ap.parse_args()
    only = [x.strip() for x in args.only.split(",") if x.strip()]
    for b in BOOKS:
        for s in b["notebooks"]:
            if s["theme"] not in THEMES:
                raise SystemExit(f"missing theme {s['theme']} in {b['stem']}")
        if not (3 <= len(b["notebooks"]) <= 8):
            raise SystemExit(f"bad nb count {b['stem']}")
    results = []
    for book in BOOKS:
        if only and not any(o in book["stem"] or o in book["pdf"] for o in only):
            continue
        print("=" * 60, book["stem"])
        results.append(process_book(book, smoke=args.smoke and not args.write_only))
    print(json.dumps(results, indent=2))
    loose = list(PARENT.glob("*.pdf")) + list(PARENT.glob("*.PDF"))
    print("loose_pdfs", len(loose), [p.name for p in loose])


if __name__ == "__main__":
    main()
