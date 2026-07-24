#!/usr/bin/env python3
"""Build Intraday_Patterns_in_FX_Returns_and_Realized_Volatility.ipynb."""

from __future__ import annotations

import nbformat as nbf
from pathlib import Path

OUT = Path(__file__).resolve().parent / (
    "Intraday_Patterns_in_FX_Returns_and_Realized_Volatility.ipynb"
)

nb = nbf.v4.new_notebook()
cells: list = []


def md(src: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(src.strip() + "\n"))


def code(src: str) -> None:
    cells.append(nbf.v4.new_code_cell(src.strip() + "\n"))


md(
    """
# Intraday Patterns in FX Returns and Realized Volatility (Hao Zhang 2018)

Practical research notebook for **Hao Zhang**, *Intraday Patterns in Foreign Exchange
Returns and Realized Volatility* (*Finance Research Letters*, 2018; SSRN 3138756).
Colocated PDF: `Intraday Patterns in Foreign Exchange Returns and Realized Volatility.pdf`
under `papers/delta-hedging/`.

This is a **Rich Focus+Extract** of the paper's *implementable* channel —
**hourly log returns** (Eq. 1), **four mutually exclusive trading sessions**
(domestic / LDN–NY overlap / U.S. / non-U.S.), **session returns** $R_t$ and
**session realized volatility**
$RV_t=\\sqrt{\\sum_{i=1}^{n} r_i^2}$, mean / Welch tests for H1–H2, and the
**risk–return interaction** regression (Eq. 4) — **not** a full 16-currency
Thomson Reuters Datastream 2010–2015 panel, and **not** production GARCH MLE
(`arch` / `statsmodels` are not in the lab venv).

Empirics use **Binance USD-M Vision `trades`** (every fill; preferred over
`aggTrades`) via `papers/_utils` for **BTCUSDT as an FX proxy**.

### Paper claims (deepresearch)

1. **Home currencies depreciate in domestic hours** and tend to **appreciate in
   U.S. hours after London closes** (Breedon–Ranaldo / Ranaldo-style pattern),
   across 16 USD pairs including capital-control names (BRL, CNY, INR).
2. Sessions (local / NY clocks): domestic ≈ 08:00–16:00 local; U.S. 08:00–17:00 NY;
   LDN–NY overlap 08:00–11:00 NY; non-U.S. = residual non-overlapping hours.
   Example (JPY, NY winter): domestic 23:00–07:00 GMT, non-U.S. 07:00–13:00,
   LDN–NY 13:00–16:00, U.S. 16:00–22:00 GMT.
3. **H1–H2:** two-sample $t$ / Welch $F$ on session means; GARCH(1,1) dummies
   (Eqs. 2–3) confirm signs under heteroskedasticity.
4. **H3 / Eq. 4:** $R_t=\\theta+\\varphi RV_t+\\xi_1 RV_t d^{\\mathrm{LDN}}_t
   +\\xi_2 RV_t d^{\\mathrm{US}}_t+\\xi_3 RV_t d^{\\mathrm{nonUS}}_t+\\varepsilon_t$.
   $\\varphi<0$ (domestic): higher RV → lower $R$ (home depreciation).
   $\\xi_j$ capture **changes** in the risk–return slope in foreign sessions
   (Berger et al. order-flow × price-impact story; $RV$ as joint proxy).
5. Mechanism: transactions + liquidity / order-flow hypotheses; $RV$ stands in for
   order flow × market sensitivity when flow is unobserved.

### Focus

Reproduce the **session clock**, **cumulative hourly return profile** (Fig. 1
style), **session mean table**, and **Eq. 4 slope pattern** on a short BTCUSDT
`trades` sample. Smoke-scale OLS + HC1 replaces paper GARCH(1,1).

### BTC as FX proxy (document)

| Paper | This notebook |
|---|---|
| Spot FX mid, USD per foreign unit | BTCUSDT last trade, USD per BTC |
| Positive $r_t$ = foreign appreciation | Positive $r_t$ = BTC up vs USD |
| Currency-specific domestic hours | **Asia / Tokyo clock** as “domestic” block (JPY GMT windows, winter) |
| Mon–Fri Datastream hours | Crypto **24/7**; no weekend filter |
| GARCH(1,1) Eqs. 2–4 | OLS + HC1; optional fixed GARCH filter on residuals |
| 2010–2015 × 16 pairs | Smoke lookback of Vision `trades` (days) |

This is a **microstructure-calendar proxy**, not a claim that BTC has a national
“home currency.” Asia is the domestic stand-in because it matches the paper’s
JPY example and a large crypto liquidity block.
"""
)

code(
    """
from __future__ import annotations

import io
import sys
import warnings
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image, display
from numpy.linalg import lstsq
from scipy import stats

warnings.filterwarnings("ignore", category=RuntimeWarning)


def show_fig(fig=None) -> None:
    fig = fig or plt.gcf()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    display(Image(data=buf.getvalue()))


plt.rcParams.update({
    "figure.figsize": (10, 4.5),
    "axes.grid": True,
    "grid.alpha": 0.3,
})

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
LOOKBACK_DAYS = 3  # prefer trades; match Vision cache when present
ANNUALIZE = 365

# JPY-style winter GMT windows (paper §2 example) — Asia = domestic proxy
SESSION_HOURS: dict[str, tuple[int, int]] = {
    # label: (start_hour_inclusive, end_hour_exclusive) in UTC; overnight ok
    "domestic": (23, 7),   # Tokyo 08:00–16:00 winter
    "non_us": (7, 13),     # Europe block
    "ldn_ny": (13, 16),    # 08:00–11:00 NY EST
    "us": (16, 22),        # 11:00–17:00 NY EST
}
# 22:00–23:00 UTC leftover → attach to domestic (pre-Tokyo)
LEFTOVER_TO = "domestic"

PDF = (
    NB_ROOT
    / "papers"
    / "delta-hedging"
    / "Intraday Patterns in Foreign Exchange Returns and Realized Volatility.pdf"
)

print(f"NB_ROOT={NB_ROOT}")
print(f"DATA_DIR={DATA_DIR} exists={DATA_DIR.exists()}")
print(f"PDF exists={PDF.exists()}: {PDF.name}")
print(
    f"{SYMBOL} | lookback={LOOKBACK_DAYS}d | prefer Vision trades | "
    f"sessions=JPY-GMT Asia-domestic | Zhang 2018 Focus+Extract"
)
"""
)

md(
    """
## 1. Data — Vision `trades` → hourly log returns

Prefer raw **`load_or_download_trades`**. Resample to 1-minute last-trade prices,
then to **hourly last** (paper’s Datastream cadence). Hourly excess return
(Eq. 1):

$$r_t = \\log(P_t / P_{t-1})$$

with $P_t$ = USD per BTC (paper: USD per foreign unit). Positive $r_t$ =
BTC appreciation vs USD.
"""
)

code(
    """
def trades_to_hourly(symbol: str, start: date, end: date) -> pd.Series:
    raw = load_or_download_trades(symbol, start, end, data_dir=DATA_DIR)
    raw = raw.copy()
    raw["time"] = pd.to_datetime(raw["time"], utc=True)
    raw = raw.sort_values("time")
    px = raw.set_index("time")["price"].astype(float)
    m1 = px.resample("1min").last().dropna()
    h1 = m1.resample("1h").last().dropna()
    h1.name = symbol
    return h1, m1, len(raw)


end = date.today()
start = end - timedelta(days=LOOKBACK_DAYS)
cached = sorted(DATA_DIR.glob(f"{SYMBOL}_trades_*.parquet"))
if cached:
    name = cached[-1].stem  # BTCUSDT_trades_YYYYMMDD_YYYYMMDD
    parts = name.split("_")
    if len(parts) >= 4:
        try:
            d0 = date(int(parts[-2][:4]), int(parts[-2][4:6]), int(parts[-2][6:8]))
            d1 = date(int(parts[-1][:4]), int(parts[-1][4:6]), int(parts[-1][6:8]))
            # reuse widest cached trades window when it covers smoke lookback
            if d1 > d0 and (d1 - d0).days >= LOOKBACK_DAYS:
                start, end = d0, d1
                print(f"Reusing trades cache window [{start}, {end})")
        except ValueError:
            pass

hourly, m1, n_trades = trades_to_hourly(SYMBOL, start, end)
r_h = np.log(hourly / hourly.shift(1)).dropna()
r_h.name = "r_hourly"

print(
    f"trades rows={n_trades:,} | 1m bars={len(m1):,} | "
    f"hourly px={len(hourly):,} | hourly r={len(r_h):,}"
)
print(f"range UTC: {r_h.index.min()} → {r_h.index.max()}")
print(f"mean hourly r={r_h.mean():.6e} | ann. vol≈{r_h.std()*np.sqrt(24*ANNUALIZE):.2%}")
display(r_h.head())
"""
)

md(
    """
## 2. Trading sessions — Asia-domestic FX clock

Paper partitions each GMT day into **domestic / LDN–NY / U.S. / non-U.S.**
(exclusive). We reuse the **JPY winter GMT** example as the BTC “domestic” =
Asia block. Session return $R_t$ = sum of hourly $r$ in the session; session
realized vol (paper §2):

$$RV_t = \\sqrt{\\sum_{i=1}^{n} r_i^2}$$

No DST adjustment in this smoke (fixed winter windows).
"""
)

code(
    """
SESSION_ORDER = ["domestic", "ldn_ny", "us", "non_us"]


def hour_to_session(hour: int) -> str:
    for label, (a, b) in SESSION_HOURS.items():
        if a < b:
            if a <= hour < b:
                return label
        else:  # overnight
            if hour >= a or hour < b:
                return label
    return LEFTOVER_TO


def build_session_panel(r: pd.Series) -> pd.DataFrame:
    df = r.to_frame("r")
    df["hour"] = df.index.hour
    df["session"] = df["hour"].map(hour_to_session)
    # calendar key: for overnight domestic, attribute to the UTC date of the
    # 00:00–07:00 block (session "day" ends at 07:00 UTC)
    ts = df.index
    sess_day = ts.tz_convert("UTC").normalize()
    # hours 23:00 belong to next calendar day's Asia session
    late = df["hour"] >= 23
    sess_day = sess_day + pd.to_timedelta(late.astype(int), unit="D")
    df["sess_day"] = sess_day

    rows = []
    for (day, sess), g in df.groupby(["sess_day", "session"], sort=True):
        rr = g["r"].to_numpy(float)
        if len(rr) == 0:
            continue
        rows.append({
            "sess_day": day,
            "session": sess,
            "n_hours": len(rr),
            "R": float(rr.sum()),
            "RV": float(np.sqrt(np.sum(rr ** 2))),
            "mean_r": float(rr.mean()),
        })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    out["session"] = pd.Categorical(out["session"], categories=SESSION_ORDER, ordered=True)
    return out.sort_values(["sess_day", "session"]).reset_index(drop=True)


panel = build_session_panel(r_h)
print("session panel head:")
display(panel.head(12))
print("counts by session:")
display(panel.groupby("session", observed=True).size().rename("n_sessions"))
print("hour → session map:")
for h in range(24):
    print(f"  {h:02d}:00 UTC → {hour_to_session(h)}")
"""
)

md(
    """
## 3. Cumulative hourly profile (Fig. 1 style)

Mean cumulative return from 00:00 **local Asia (JST = UTC+9)** over an average
day in the sample. Shaded band = domestic Tokyo 08:00–16:00 JST.
"""
)

code(
    """
# Map each hourly return to JST local hour; average across sample days
jst = r_h.copy()
jst.index = jst.index.tz_convert("Asia/Tokyo")
by_hour = jst.groupby(jst.index.hour).mean()
# ensure 0..23
by_hour = by_hour.reindex(range(24)).fillna(0.0)
cum = by_hour.cumsum()

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(cum.index, cum.values * 100, marker="o", ms=4, lw=1.5, color="#1a5f7a")
ax.axvspan(8, 16, color="#1a5f7a", alpha=0.12, label="domestic (JST 08–16)")
ax.axhline(0, color="k", lw=0.6)
ax.set_xlabel("Local hour (JST)")
ax.set_ylabel("Mean cum. return (%)")
ax.set_title(
    f"{SYMBOL} Fig.1-style mean cumulative hourly return "
    f"(Asia-local; n_hours={len(r_h)})"
)
ax.set_xticks(range(0, 24, 2))
ax.legend(loc="best")
show_fig(fig)

dom_move = float(cum.loc[16] - cum.loc[8]) if 16 in cum.index else float("nan")
sign = "depreciation" if dom_move < 0 else "appreciation"
print(
    f"mean cum move over domestic JST 08→16: {dom_move*100:.4f}% "
    f"({sign} of BTC vs USD)"
)
"""
)

md(
    """
## 4. H1–H2 — session means, $t$-tests, Welch $F$ (Table 1 style)

Paper: domestic means often **negative**; U.S. session often **positive**.
We report session mean $R$ (percent), one-sample $t$ vs 0, pairwise Welch $t$
vs domestic, and Welch ANOVA across four sessions. Smoke OLS of

$$R_t = \\sum_{j=1}^{4} \\beta_j d_{j,t} + \\varepsilon_t$$

(no AR lags; paper picks $k$ by SIC under GARCH) with HC1 robust SE.
"""
)

code(
    """
def one_sample_t(x: np.ndarray) -> tuple[float, float]:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return float("nan"), float("nan")
    t, p = stats.ttest_1samp(x, 0.0)
    return float(t), float(p)


def welch_pair(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    a = np.asarray(a, float); b = np.asarray(b, float)
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if len(a) < 2 or len(b) < 2:
        return float("nan"), float("nan")
    t, p = stats.ttest_ind(a, b, equal_var=False)
    return float(t), float(p)


def ols_hc1(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # β, HC1 SE, t-stat for y = X β
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    beta, _, _, _ = lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    # HC1: (n/(n-k)) * (X' diag(e^2) X)
    meat = X.T @ (resid[:, None] ** 2 * X)
    try:
        xtx_inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        xtx_inv = np.linalg.pinv(X.T @ X)
    cov = (n / max(n - k, 1)) * (xtx_inv @ meat @ xtx_inv)
    se = np.sqrt(np.clip(np.diag(cov), 0, None))
    with np.errstate(divide="ignore", invalid="ignore"):
        tstat = beta / se
    return beta, se, tstat


# --- Table 1 style ---
tab_rows = []
dom_R = panel.loc[panel["session"] == "domestic", "R"].to_numpy()
for sess in SESSION_ORDER:
    x = panel.loc[panel["session"] == sess, "R"].to_numpy()
    t0, p0 = one_sample_t(x)
    tw, pw = welch_pair(dom_R, x) if sess != "domestic" else (float("nan"), float("nan"))
    tab_rows.append({
        "session": sess,
        "n": len(x),
        "mean_R_%": 100 * float(np.nanmean(x)) if len(x) else float("nan"),
        "std_R_%": 100 * float(np.nanstd(x, ddof=1)) if len(x) > 1 else float("nan"),
        "t_vs_0": t0,
        "p_vs_0": p0,
        "welch_t_vs_dom": tw,
        "welch_p_vs_dom": pw,
    })
table1 = pd.DataFrame(tab_rows)
display(table1.round(4))

# Welch ANOVA across sessions
groups = [panel.loc[panel["session"] == s, "R"].dropna().to_numpy() for s in SESSION_ORDER]
groups = [g for g in groups if len(g) >= 2]
if len(groups) >= 2:
    F, pF = stats.f_oneway(*groups)  # classic; note paper uses Welch F
    # Welch-like via scipy 1.8+? use bartlett note; approximate with f_oneway + note
    print(f"ANOVA F (equal-var approx; paper=Welch) = {F:.3f}, p={pF:.4g}")
else:
    F, pF = float("nan"), float("nan")
    print("ANOVA skipped — need ≥2 sessions with ≥2 obs")

# Dummy OLS (Eq.2 without AR / GARCH)
y = panel["R"].to_numpy(float)
D = pd.get_dummies(panel["session"], dtype=float)
# drop nothing — full set of 4 dummies, no intercept (matches paper ∑ β_j d_j)
beta_d, se_d, t_d = ols_hc1(y, D[SESSION_ORDER].to_numpy())
eq2 = pd.DataFrame({
    "session": SESSION_ORDER,
    "beta": beta_d,
    "se_HC1": se_d,
    "t_HC1": t_d,
})
print("Eq.2-style session dummies (OLS+HC1; no GARCH):")
display(eq2.round(6))

fig, ax = plt.subplots(figsize=(8, 4))
means = [100 * panel.loc[panel["session"] == s, "R"].mean() for s in SESSION_ORDER]
ax.bar(SESSION_ORDER, means, color=["#1a5f7a", "#57c5b6", "#159895", "#002B5B"])
ax.axhline(0, color="k", lw=0.6)
ax.set_ylabel("Mean session return (%)")
ax.set_title(f"{SYMBOL} mean session $R$ (Asia-domestic clock)")
show_fig(fig)
"""
)

md(
    """
## 5. H3 — session returns vs realized volatility (Eq. 4)

$$
R_t = \\theta + \\varphi\\,RV_t + \\xi_1 RV_t d^{\\mathrm{LDN}}_t
+ \\xi_2 RV_t d^{\\mathrm{US}}_t + \\xi_3 RV_t d^{\\mathrm{nonUS}}_t + \\varepsilon_t
$$

$\\varphi$ = domestic RV slope; $\\xi_j$ = **difference** vs domestic.
Paper: $\\varphi<0$ for most FX; foreign $\\xi$ often positive (risk–return
sign flip). Smoke: OLS + HC1 (paper: GARCH(1,1)).
"""
)

code(
    """
p = panel.copy()
p["d_ldn"] = (p["session"] == "ldn_ny").astype(float)
p["d_us"] = (p["session"] == "us").astype(float)
p["d_non"] = (p["session"] == "non_us").astype(float)
p["RV_ldn"] = p["RV"] * p["d_ldn"]
p["RV_us"] = p["RV"] * p["d_us"]
p["RV_non"] = p["RV"] * p["d_non"]

y4 = p["R"].to_numpy(float)
X4 = np.column_stack([
    np.ones(len(p)),
    p["RV"].to_numpy(float),
    p["RV_ldn"].to_numpy(float),
    p["RV_us"].to_numpy(float),
    p["RV_non"].to_numpy(float),
])
names4 = ["theta", "phi_dom", "xi_ldn", "xi_us", "xi_non"]
b4, se4, t4 = ols_hc1(y4, X4)
eq4 = pd.DataFrame({"coef": names4, "beta": b4, "se_HC1": se4, "t_HC1": t4})
# implied foreign slopes = phi + xi
eq4_implied = pd.DataFrame({
    "session": ["domestic", "ldn_ny", "us", "non_us"],
    "RV_slope": [b4[1], b4[1] + b4[2], b4[1] + b4[3], b4[1] + b4[4]],
})
print("Eq.4 OLS+HC1:")
display(eq4.round(6))
print("Implied RV→R slopes by session:")
display(eq4_implied.round(6))

# Scatter R vs RV colored by session
fig, ax = plt.subplots(figsize=(9, 4.5))
colors = {
    "domestic": "#1a5f7a",
    "ldn_ny": "#57c5b6",
    "us": "#159895",
    "non_us": "#002B5B",
}
for sess in SESSION_ORDER:
    m = p["session"] == sess
    ax.scatter(
        p.loc[m, "RV"] * 100,
        p.loc[m, "R"] * 100,
        s=36,
        alpha=0.85,
        label=sess,
        color=colors[sess],
    )
ax.axhline(0, color="k", lw=0.5)
ax.set_xlabel("Session RV (%)")
ax.set_ylabel("Session return R (%)")
ax.set_title(f"{SYMBOL} Eq.4 view — $R$ vs $RV$ by session")
ax.legend(loc="best", fontsize=8)
show_fig(fig)

# Optional: demean R within session and show correlation with RV
corr_rows = []
for sess in SESSION_ORDER:
    m = p["session"] == sess
    if m.sum() < 3:
        corr_rows.append({"session": sess, "corr_R_RV": float("nan"), "n": int(m.sum())})
        continue
    c = float(np.corrcoef(p.loc[m, "R"], p.loc[m, "RV"])[0, 1])
    corr_rows.append({"session": sess, "corr_R_RV": c, "n": int(m.sum())})
corr_tab = pd.DataFrame(corr_rows)
print("Within-session corr(R, RV):")
display(corr_tab.round(4))
"""
)

md(
    """
## 6. Focus+Extract summary
"""
)

code(
    """
summary = {
    "paper": "Hao Zhang (2018) Intraday Patterns in FX Returns and Realized Volatility — Focus+Extract",
    "pdf": PDF.name,
    "pdf_exists": bool(PDF.exists()),
    "symbol": SYMBOL,
    "prefer": "Vision trades",
    "fx_proxy_note": (
        "BTCUSDT USD-per-BTC ≈ paper USD-per-FX; Asia/Tokyo JPY-GMT windows as domestic"
    ),
    "lookback_days_requested": LOOKBACK_DAYS,
    "sample_start": str(start),
    "sample_end": str(end),
    "n_trades": int(n_trades),
    "n_hourly_r": int(len(r_h)),
    "n_session_obs": int(len(panel)),
    "dom_mean_R_%": float(table1.loc[table1["session"] == "domestic", "mean_R_%"].iloc[0]),
    "us_mean_R_%": float(table1.loc[table1["session"] == "us", "mean_R_%"].iloc[0]),
    "dom_cum_JST_08_16_%": float(dom_move * 100),
    "anova_F": float(F),
    "anova_p": float(pF),
    "eq4_phi_dom": float(b4[1]),
    "eq4_xi_ldn": float(b4[2]),
    "eq4_xi_us": float(b4[3]),
    "eq4_xi_non": float(b4[4]),
    "estimator": "OLS+HC1 (paper GARCH(1,1) not fit — no arch/statsmodels; short smoke sample)",
    "data_gap": (
        "16 FX Datastream 2010–2015 Mon–Fri hourly mids + DST → BTCUSDT Vision trades "
        f"~{LOOKBACK_DAYS}d 24/7; Asia clock proxy; no order-flow"
    ),
}

print("=== Zhang 2018 Focus+Extract summary ===")
for k, v in summary.items():
    print(f"  {k}: {v}")

sign_dom = "neg" if summary["dom_mean_R_%"] < 0 else "pos"
sign_us = "pos" if summary["us_mean_R_%"] > 0 else "neg"
print(
    f"\\nFocus+Extract: Asia-dom mean R={summary['dom_mean_R_%']:.4f}% ({sign_dom}); "
    f"US mean R={summary['us_mean_R_%']:.4f}% ({sign_us}); "
    f"JST domestic cum={summary['dom_cum_JST_08_16_%']:.4f}%; "
    f"Eq4 φ_dom={summary['eq4_phi_dom']:.4f}, "
    f"ξ_US={summary['eq4_xi_us']:.4f}; "
    f"n_sess={summary['n_session_obs']}."
)
print("Done — Intraday FX Returns & RV Focus+Extract smoke complete.")
"""
)

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    },
    "language_info": {"name": "python", "pygments_lexer": "ipython3"},
}
OUT.write_text(nbf.writes(nb), encoding="utf-8")
print(f"Wrote {OUT}")
