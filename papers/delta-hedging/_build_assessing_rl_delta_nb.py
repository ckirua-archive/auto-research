#!/usr/bin/env python3
"""Generate Assessing_Reinforcement_Delta_Hedging.ipynb (Zhang–Assa–Kenyon 2021)."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent / "Assessing_Reinforcement_Delta_Hedging.ipynb"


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
# Assessing Reinforcement Delta Hedging (Zhang–Assa–Kenyon 2021)

Practical research notebook for **Haodong Zhang, Hirbod Assa & Chris Kenyon**,
*Assessing reinforcement delta hedging* (SSRN 3918375, 6 Sep 2021), colocated as
`Assessing reinforcement delta hedging.pdf` under `papers/delta-hedging/`.

This is a **Rich Focus+Extract** of the paper's *implementable* channel —
a **single** actor–critic agent learning European-call replication in a pure
Black–Scholes world with a **terminal-only** reward
$r_T=-|(S_T-K)^+-(X_T+Y_T)|$, the diagnosis that **vanilla DDPG fails** to
recover $\Delta_{\mathrm{BS}}=\Phi(d_+)$, and the fix via **average / median
ensembles** of independently trained agents — **not** a Keras-RL 45k-episode
reproduction of Appendix Figures 3–18, nor multi-NN-per-timestep Deep Hedging
(Buehler et al. 2019).

Empirics use **Binance USD-M Vision `trades`** (every fill; preferred over
`aggTrades`) via `papers/_utils` for **BTCUSDT**, plus optional **eapi**
European marks for live ATM IV / $r$. Lab RL uses a **numpy mini-DDPG**
proxy (tiny actor–critic + OU exploration + replay) — same terminal-reward /
single-agent / ensemble structure as the paper.

### Paper claims (deepresearch)

1. **Literature gap (Table 1).** Prior RL hedges either fit a **new net each
   timestep** (Buehler, Halperin FQI) or score **multi-step** wealth / cost
   objectives (Kolm–Ritter, Cao et al., Giurca–Borovkova). This paper asks
   whether a **single** agent can learn from the **final payoff only**.
2. **BS lab.** ATM European call, $S_0=K=100$, $r=0.03$, $\sigma=0.2$,
   $N=100$ rehedges on $[0,1]$; $\Delta_{\mathrm{BS}}=\Phi(d_+)$.
3. **Environment.** State $(S_t,T-t,Z_t)$ with self-financing wealth
   $Z_t=X_t+Y_t$; action = stock holding $a_t\in(0,1)$ (sigmoid actor).
4. **Terminal reward.** $r_t=0$ for $t<T$ and
   $r_T=-|(S_T-K)^+-(X_T+Y_T)|$ — hedging, not investing.
5. **Negative result.** DDPG alone (even 12k–45k episodes, $64^4$ nets) stays
   unstable: mean $|e^{\mathrm{Total}}|$ large (Table 2: $\mathbb{E}e\approx 2.85$,
   $\mathbb{E}e_a\approx 26.98$ over 100 fits).
6. **Diagnosis.** Cross-sections of $a(S)$ at fixed $\tau$ miss the analytic
   $\Delta$ in the ATM region; more episodes do not fix it.
7. **Ensemble fix.** Average / median of $M$ independent fits cuts absolute
   error sharply by $M\approx 20$ (Tables 3–4); median tracks the analytic
   surface more closely. Ensemble hedging errors approach discrete BS delta
   itself (Table 5), which converges only **logarithmically** in $N$ (Table 6).

### Focus

Smoke-scale BS lab: train $M$ mini-DDPG agents with terminal-only reward →
measure eqs. (3)–(4) errors → average / median ensembles → diagnosis
cross-section at fixed $\tau$ → pathwise hedge P&L on BTCUSDT `trades` bars
pinned to eapi ATM $\sigma$ when available.

### Extract

> We observe that a DDPG method alone is very unlikely to find a proper hedging
> strategy even by increasing the number of the training episodes or
> hyper-parameter tuning. … after employing some standard methods, i.e. average
> and median, we observed that the accuracy and the stability of the hedging
> strategies improved even with few training episodes ($<10{,}000$) and few
> models ensembled ($<50$).

### Paper $\leftrightarrow$ notebook map

| Paper | This notebook |
|---|---|
| Keras-RL DDPG, $64^4$, OU noise | Numpy mini-DDPG (2×32), OU + replay |
| 10k episodes × 100 models | Smoke: few hundred eps × $M{\le}12$ |
| Eqs. (3)–(4) $e^{\mathrm{Total}},e_a^{\mathrm{Total}}$ | Monte-Carlo grid vs $\Phi(d_+)$ |
| Tables 3–4 ensemble vs $M$ | Sweep $M\in\{1,4,8,12\}$ |
| Table 5 path hedge error | Discrete BS / avg / med P&L on GBM + BTC |
| Table 6 $\Delta$ vs $N$ | Mean \|wealth error\| vs rehedge count |
| SPX / equity tape | **Proxy:** BTCUSDT Vision `trades` + eapi |

### Practical subset & limitations

- Mini-DDPG ≠ Keras-RL; absolute error levels will not match Table 2.
- $N_{\mathrm{steps}}$, episodes, and $M$ are smoke-sized for runtime.
- Crypto path is incomplete-market noise; paper's claim is BS-complete.
- eapi Europeans pin $\sigma,r$; not a listed equity option book.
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
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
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
LOOKBACK_DAYS = 1  # prefer trades; keep smoke + cache light
ANNUALIZE = 365
EAPI = "https://eapi.binance.com"
RNG = np.random.default_rng(3918375)

# Paper lab (§2.4) — smoke-shrunk N_STEPS / episodes / M
S0_LAB, K_LAB, R_LAB, SIG_LAB, T_LAB = 100.0, 100.0, 0.03, 0.20, 1.0
N_STEPS = 20          # paper: 100
N_EPISODES = 250      # paper: 10_000 per model
N_MODELS = 8          # paper: 100
BATCH = 64
REPLAY = 3_000
EVAL_PATHS = 150
ENSEMBLE_MS = (1, 4, 8)

PDF = (
    NB_ROOT
    / "papers"
    / "delta-hedging"
    / "Assessing reinforcement delta hedging.pdf"
)

print(f"NB_ROOT={NB_ROOT}")
print(f"DATA_DIR={DATA_DIR} exists={DATA_DIR.exists()}")
print(f"PDF exists={PDF.exists()}: {PDF.name}")
print(
    f"{SYMBOL} | lookback={LOOKBACK_DAYS}d | prefer Vision trades | "
    f"lab N={N_STEPS} eps={N_EPISODES} M={N_MODELS} | "
    f"Zhang–Assa–Kenyon Focus+Extract"
)
"""
    )
)

cells.append(
    md(
        r"""
## 1. Data — Vision `trades` → 1m / 5m RV (+ optional eapi ATM)

Prefer raw **`load_or_download_trades`**. Build 1-minute last-trade bars and a
5-minute realized-vol proxy. Optional eapi marks pin ATM implied vol and $r$
for the BTC path hedge (lab still uses paper $r,\sigma$).
"""
    )
)

cells.append(
    code(
        r"""
end = date.today()
start = end - timedelta(days=LOOKBACK_DAYS)

raw = load_or_download_trades(SYMBOL, start, end, data_dir=DATA_DIR)
raw = raw.copy()
raw["time"] = pd.to_datetime(raw["time"], utc=True)
raw = raw.sort_values("time")
px_col = "price" if "price" in raw.columns else raw.columns[1]

m1 = (
    raw.set_index("time")[px_col]
    .astype(float)
    .resample("1min")
    .last()
    .dropna()
)
print(
    f"trades->1m: {m1.index.min()} -> {m1.index.max()} | n={len(m1):,} | "
    f"last={float(m1.iloc[-1]):,.2f}"
)

m5 = m1.resample("5min").last().dropna()
r5 = np.log(m5 / m5.shift(1)).dropna()
sigma_trades = float(r5.std() * np.sqrt(ANNUALIZE * 24 * 12))
S0_btc = float(m1.iloc[-1])
print(f"S0(trades last)={S0_btc:,.2f} | sigma_5mRV={sigma_trades:.2%}")


def load_eapi_marks() -> pd.DataFrame | None:
    for name in (
        "BTCUSDT_eapi_option_marks.parquet",
        "BTCUSDT_eapi_marks_ivs_forecast.parquet",
    ):
        p = DATA_DIR / name
        if p.exists():
            try:
                df = pd.read_parquet(p)
                if len(df):
                    print(f"loaded eapi {name} | rows={len(df):,}")
                    return df
            except Exception as exc:
                print(f"eapi read skip {name}: {exc}")
    try:
        resp = requests.get(
            f"{EAPI}/eapi/v1/mark", params={"underlying": SYMBOL}, timeout=30
        )
        resp.raise_for_status()
        rows = resp.json()
        if isinstance(rows, list) and rows:
            print(f"fetched live eapi marks | n={len(rows):,}")
            return pd.DataFrame(rows)
    except Exception as exc:
        print(f"eapi live skip: {exc}")
    return None


eapi_raw = load_eapi_marks()
eapi_ok = False
eapi_iv = None
eapi_r = 0.0
eapi_T = 30 / ANNUALIZE
eapi_src = "trades RV"
S_idx = S0_btc

if eapi_raw is not None and len(eapi_raw):
    eapi = eapi_raw.copy()
    # normalize common column names
    rename = {
        "markIV": "mark_iv",
        "markPrice": "mark_price",
        "indexPrice": "index_price",
        "strikePrice": "strike",
    }
    eapi = eapi.rename(columns={k: v for k, v in rename.items() if k in eapi.columns})
    if "side" not in eapi.columns and "symbol" in eapi.columns:
        eapi["side"] = eapi["symbol"].astype(str).str[-1]
    eapi["side"] = eapi["side"].astype(str).str.upper()
    for c in ("mark_iv", "delta", "strike", "mark_price", "index_price", "T", "rf"):
        if c in eapi.columns:
            eapi[c] = pd.to_numeric(eapi[c], errors="coerce")
    if "mark_iv" in eapi.columns and eapi["mark_iv"].median(skipna=True) > 3:
        eapi["mark_iv"] = eapi["mark_iv"] / 100.0
    if "index_price" in eapi.columns and eapi["index_price"].notna().any():
        S_idx = float(eapi["index_price"].dropna().iloc[-1])
    if "rf" in eapi.columns:
        eapi_r = float(eapi["rf"].fillna(0.0).median())
    if "T" not in eapi.columns and "expiryDate" in eapi.columns:
        exp = pd.to_datetime(eapi["expiryDate"], utc=True, errors="coerce")
        now = pd.Timestamp.utcnow()
        eapi["T"] = (exp - now).dt.total_seconds() / (365.25 * 24 * 3600)
    calls = eapi.loc[eapi["side"].str.startswith("C")].copy()
    if len(calls) and "strike" in calls.columns and "mark_iv" in calls.columns:
        calls = calls.dropna(subset=["strike", "mark_iv"])
        calls = calls.loc[calls["mark_iv"].between(0.05, 2.0)]
        if "T" in calls.columns:
            calls = calls.loc[calls["T"].between(3 / ANNUALIZE, 1.0)]
        if len(calls):
            calls["_m"] = (calls["strike"] - S_idx).abs()
            row = calls.sort_values("_m").iloc[0]
            eapi_iv = float(row["mark_iv"])
            if "T" in calls.columns and np.isfinite(row.get("T", np.nan)):
                eapi_T = float(row["T"])
            eapi_ok = True
            eapi_src = (
                f"eapi ATM K={float(row['strike']):,.0f}"
                + (f" T={eapi_T:.4f}y" if eapi_ok else "")
            )
            print(
                f"eapi ATM IV={eapi_iv:.2%} | {eapi_src} | "
                f"index~{S_idx:,.2f} | r≈{eapi_r:.4f}"
            )

if not eapi_ok:
    eapi_iv = sigma_trades if np.isfinite(sigma_trades) and sigma_trades > 0 else 0.5
    eapi_src = "trades 5m RV (eapi unavailable)"
    print(f"eapi offline — sigma_imp={eapi_iv:.2%} from trades RV, r=0")

sigma_btc = float(eapi_iv)
r_btc = float(eapi_r)
print(
    f"BTC hedge pins: S0={S0_btc:,.2f} σ={sigma_btc:.2%} ({eapi_src}) r={r_btc:.4f}"
)
"""
    )
)

cells.append(
    md(
        r"""
## 2. Black–Scholes primitives + discrete self-financing hedge

Paper §§2.1–2.3: GBM under $Q$ ($\mu=r$), call price (2), $\Delta=\Phi(d_+)$,
replicating portfolio $(a_t,b_t)=(\Phi(d_+),-Ke^{-r\tau}\Phi(d_-))$. Discrete
self-financing step matches §4.1:
$X_{t+1}=(1+r_{\Delta})(Z_t-a_t S_t)$, $Y_{t+1}=a_t S_{t+1}$, $Z=X+Y$.
"""
    )
)

cells.append(
    code(
        r"""
def bs_d1_d2(S, K, T, r, sigma):
    S, K, T, r, sigma = [np.asarray(x, dtype=float) for x in (S, K, T, r, sigma)]
    T = np.maximum(T, 1e-12)
    sigma = np.maximum(sigma, 1e-12)
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    return d1, d2


def bs_call(S, K, T, r, sigma):
    d1, d2 = bs_d1_d2(S, K, T, r, sigma)
    return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)


def bs_delta(S, K, T, r, sigma):
    d1, _ = bs_d1_d2(S, K, T, r, sigma)
    return norm.cdf(d1)


def gbm_paths(n_paths, n_steps, S0, r, sigma, T, rng):
    dt = T / n_steps
    z = rng.standard_normal((n_paths, n_steps))
    log_inc = (r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z
    logS = np.cumsum(log_inc, axis=1)
    S = S0 * np.exp(logS)
    return np.concatenate([np.full((n_paths, 1), S0), S], axis=1)


def discrete_hedge_pnl(S_path, K, r, sigma, T, delta_fn):
    # Long call financed by BS premium; rehedge with delta_fn(S, tau).
    n = len(S_path) - 1
    dt = T / n
    S0 = float(S_path[0])
    prem = float(bs_call(S0, K, T, r, sigma))
    a = float(delta_fn(S0, T))
    cash = prem - a * S0
    for i in range(n):
        cash *= math.exp(r * dt)
        tau = T - (i + 1) * dt
        if i < n - 1:
            a_new = float(delta_fn(float(S_path[i + 1]), max(tau, 1e-12)))
            cash -= (a_new - a) * float(S_path[i + 1])
            a = a_new
    ST = float(S_path[-1])
    wealth = cash + a * ST
    payoff = max(ST - K, 0.0)
    return wealth - payoff


# Sanity: continuous-limit discrete BS hedge error shrinks with N (Table 6 spirit)
ns = (10, 25, 50, 100)
tab6_rows = []
for n in ns:
    paths = gbm_paths(EVAL_PATHS, n, S0_LAB, R_LAB, SIG_LAB, T_LAB, RNG)
    errs = []
    for p in paths:
        def dfn(S, tau, _s=SIG_LAB):
            return float(bs_delta(S, K_LAB, tau, R_LAB, _s))

        errs.append(discrete_hedge_pnl(p, K_LAB, R_LAB, SIG_LAB, T_LAB, dfn))
    errs = np.asarray(errs)
    tab6_rows.append(
        {
            "N": n,
            "mean_err": float(errs.mean()),
            "std_err": float(errs.std(ddof=1)),
            "mean_abs": float(np.mean(np.abs(errs))),
        }
    )
tab6 = pd.DataFrame(tab6_rows)
print("Discrete BS delta path error vs N (Table 6 spirit; smoke paths):")
display(tab6.round(4))

fig, ax = plt.subplots(figsize=(8, 3.8))
ax.plot(tab6["N"], tab6["mean_abs"], "o-", color="#1f4e79", label="mean |error|")
ax.plot(tab6["N"], tab6["std_err"], "s--", color="#c45c26", label="std error")
ax.set_xlabel("rehedge steps N")
ax.set_ylabel("terminal wealth − payoff")
ax.set_title("BS discrete hedge error shrinks slowly with N (paper Table 6)")
ax.legend(fontsize=8)
fig.tight_layout()
show_fig(fig)
"""
    )
)

cells.append(
    md(
        r"""
## 3. Numpy mini-DDPG — single agent, terminal-only reward

Paper §§3–4: actor–critic DDPG with OU exploration; reward zero until expiry.
Smoke proxy: 2-layer tanh nets (state → action $\in(0,1)$, critic $Q(s,a)$),
replay buffer, soft target updates. State features
$(S/S_{\max},\,\tau/T,\,Z/S_{\max})$ as in §4.2.
"""
    )
)

cells.append(
    code(
        r"""
def relu(x):
    return np.maximum(x, 0.0)


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -40, 40)))


@dataclass
class MLP:
    w1: np.ndarray
    b1: np.ndarray
    w2: np.ndarray
    b2: np.ndarray
    w3: np.ndarray
    b3: np.ndarray

    @staticmethod
    def init(n_in: int, n_h: int, n_out: int, rng: np.random.Generator, scale=0.15):
        return MLP(
            w1=rng.normal(0, scale, (n_in, n_h)),
            b1=np.zeros(n_h),
            w2=rng.normal(0, scale, (n_h, n_h)),
            b2=np.zeros(n_h),
            w3=rng.normal(0, scale, (n_h, n_out)),
            b3=np.zeros(n_out),
        )

    def forward(self, x: np.ndarray):
        x = np.atleast_2d(x)
        h1 = relu(x @ self.w1 + self.b1)
        h2 = relu(h1 @ self.w2 + self.b2)
        out = h2 @ self.w3 + self.b3
        return out, (x, h1, h2)

    def copy(self):
        return MLP(
            self.w1.copy(), self.b1.copy(),
            self.w2.copy(), self.b2.copy(),
            self.w3.copy(), self.b3.copy(),
        )

    def soft_update(self, other: "MLP", tau: float = 0.05):
        for a, b in (
            ("w1", "w1"), ("b1", "b1"), ("w2", "w2"),
            ("b2", "b2"), ("w3", "w3"), ("b3", "b3"),
        ):
            setattr(self, a, (1 - tau) * getattr(self, a) + tau * getattr(other, b))


class OUNoise:
    def __init__(self, dim=1, mu=0.0, theta=0.15, sigma=0.20, rng=None):
        self.mu = mu
        self.theta = theta
        self.sigma = sigma
        self.state = np.ones(dim) * mu
        self.rng = rng or np.random.default_rng()

    def reset(self):
        self.state[:] = self.mu

    def sample(self):
        dx = self.theta * (self.mu - self.state) + self.sigma * self.rng.standard_normal(
            self.state.shape
        )
        self.state = self.state + dx
        return self.state


class MiniDDPG:
    # Lightweight DDPG: actor sigmoid shares, critic scalar Q, terminal reward.

    def __init__(self, rng: np.random.Generator, n_h: int = 32, lr_a=3e-3, lr_c=3e-3):
        self.rng = rng
        self.actor = MLP.init(3, n_h, 1, rng)
        self.critic = MLP.init(4, n_h, 1, rng, scale=0.1)
        self.t_actor = self.actor.copy()
        self.t_critic = self.critic.copy()
        self.lr_a = lr_a
        self.lr_c = lr_c
        self.noise = OUNoise(rng=rng)
        self.buf: list[tuple] = []
        self.s_max = 1.5 * S0_LAB

    def _state(self, S, tau, Z):
        return np.array(
            [S / self.s_max, tau / T_LAB, Z / self.s_max], dtype=float
        )

    def act(self, S, tau, Z, explore: bool = False) -> float:
        s = self._state(S, tau, Z)
        raw, _ = self.actor.forward(s)
        a = float(sigmoid(raw[0, 0]))
        if explore:
            a = float(np.clip(a + self.noise.sample()[0], 0.0, 1.0))
        return a

    def remember(self, s, a, r, s2, done):
        self.buf.append((s, a, r, s2, done))
        if len(self.buf) > REPLAY:
            self.buf = self.buf[-REPLAY:]

    def _actor_grad(self, s_batch, a_batch):
        # dJ ≈ E[∇_a Q(s,a) ∇_θ π_θ(s)] via finite-diff on actor weights through action
        eps = 1e-3
        raw, cache = self.actor.forward(s_batch)
        a = sigmoid(raw)
        # critic sensitivity ∂Q/∂a
        sa0 = np.hstack([s_batch, a])
        sa1 = np.hstack([s_batch, np.clip(a + eps, 0, 1)])
        q0, _ = self.critic.forward(sa0)
        q1, _ = self.critic.forward(sa1)
        dq_da = (q1 - q0) / eps  # (B,1)
        # backprop sigmoid * dq_da into actor (one-step SGD on w3..w1)
        d_raw = dq_da * a * (1 - a)  # (B,1)
        x, h1, h2 = cache
        g_w3 = h2.T @ d_raw / len(s_batch)
        g_b3 = d_raw.mean(axis=0)
        dh2 = d_raw @ self.actor.w3.T
        dh2 *= (h2 > 0)
        g_w2 = h1.T @ dh2 / len(s_batch)
        g_b2 = dh2.mean(axis=0)
        dh1 = dh2 @ self.actor.w2.T
        dh1 *= (h1 > 0)
        g_w1 = x.T @ dh1 / len(s_batch)
        g_b1 = dh1.mean(axis=0)
        self.actor.w3 += self.lr_a * g_w3
        self.actor.b3 += self.lr_a * g_b3
        self.actor.w2 += self.lr_a * g_w2
        self.actor.b2 += self.lr_a * g_b2
        self.actor.w1 += self.lr_a * g_w1
        self.actor.b1 += self.lr_a * g_b1

    def _critic_grad(self, s, a, y):
        sa = np.hstack([s, a.reshape(-1, 1)])
        pred, cache = self.critic.forward(sa)
        err = (y.reshape(-1, 1) - pred)  # maximize fit → gradient ascent on -MSE
        # SGD on MSE: θ ← θ - lr * ∂MSE/∂θ with ∂MSE/∂out = -2 err / wait: MSE=(pred-y)^2
        dout = 2.0 * (pred - y.reshape(-1, 1)) / len(s)
        x, h1, h2 = cache
        g_w3 = h2.T @ dout
        g_b3 = dout.mean(axis=0) * len(s)
        dh2 = dout @ self.critic.w3.T
        dh2 *= (h2 > 0)
        g_w2 = h1.T @ dh2
        g_b2 = dh2.mean(axis=0) * len(s)
        dh1 = dh2 @ self.critic.w2.T
        dh1 *= (h1 > 0)
        g_w1 = x.T @ dh1
        g_b1 = dh1.mean(axis=0) * len(s)
        self.critic.w3 -= self.lr_c * g_w3
        self.critic.b3 -= self.lr_c * g_b3
        self.critic.w2 -= self.lr_c * g_w2
        self.critic.b2 -= self.lr_c * g_b2
        self.critic.w1 -= self.lr_c * g_w1
        self.critic.b1 -= self.lr_c * g_b1

    def learn(self, batch_size: int = BATCH):
        if len(self.buf) < batch_size:
            return
        idx = self.rng.choice(len(self.buf), size=batch_size, replace=False)
        s = np.stack([self.buf[i][0] for i in idx])
        a = np.array([self.buf[i][1] for i in idx], dtype=float)
        r = np.array([self.buf[i][2] for i in idx], dtype=float)
        s2 = np.stack([self.buf[i][3] for i in idx])
        done = np.array([self.buf[i][4] for i in idx], dtype=float)
        # target: r + (1-done) * Q'(s', π'(s'))  — only terminal r nonzero
        a2_raw, _ = self.t_actor.forward(s2)
        a2 = sigmoid(a2_raw)
        q2, _ = self.t_critic.forward(np.hstack([s2, a2]))
        y = r + (1.0 - done) * q2[:, 0]
        self._critic_grad(s, a, y)
        self._actor_grad(s, a)
        self.t_actor.soft_update(self.actor)
        self.t_critic.soft_update(self.critic)

    def run_episode(self, path: np.ndarray, explore: bool = True) -> float:
        n = len(path) - 1
        dt = T_LAB / n
        r_step = math.exp(R_LAB * dt) - 1.0
        S0 = float(path[0])
        # start with BS premium as initial wealth (fair start)
        Z = float(bs_call(S0, K_LAB, T_LAB, R_LAB, SIG_LAB))
        self.noise.reset()
        reward = 0.0
        for i in range(n):
            S = float(path[i])
            tau = T_LAB - i * dt
            s = self._state(S, tau, Z)
            a = self.act(S, tau, Z, explore=explore)  # shares
            # self-financing: hold a shares, rest in bank
            bank = Z - a * S
            S2 = float(path[i + 1])
            Z2 = bank * (1.0 + r_step) + a * S2
            tau2 = T_LAB - (i + 1) * dt
            done = i == n - 1
            if done:
                payoff = max(S2 - K_LAB, 0.0)
                reward = -abs(payoff - Z2)
                r_t = reward
            else:
                r_t = 0.0
            s2 = self._state(S2, max(tau2, 0.0), Z2)
            self.remember(s, a, r_t, s2, float(done))
            self.learn()
            Z = Z2
        return reward


def train_agent(seed: int, n_episodes: int = N_EPISODES) -> MiniDDPG:
    rng = np.random.default_rng(seed)
    agent = MiniDDPG(rng)
    # on-policy GBM episodes
    for ep in range(n_episodes):
        path = gbm_paths(1, N_STEPS, S0_LAB, R_LAB, SIG_LAB, T_LAB, rng)[0]
        agent.run_episode(path, explore=True)
        if (ep + 1) % max(n_episodes // 4, 1) == 0:
            # brief eval
            ev = []
            for _ in range(20):
                p = gbm_paths(1, N_STEPS, S0_LAB, R_LAB, SIG_LAB, T_LAB, rng)[0]
                ev.append(agent.run_episode(p, explore=False))
            print(f"  seed={seed} ep={ep+1}/{n_episodes} mean_r={np.mean(ev):.3f}")
    return agent


print(
    f"mini-DDPG setup: N_STEPS={N_STEPS} episodes/model={N_EPISODES} "
    f"models={N_MODELS} replay={REPLAY}"
)
"""
    )
)

cells.append(
    md(
        r"""
## 4. Train $M$ agents → eqs. (3)–(4) errors + diagnosis cross-section

Paper §5–6: for each fitted model compare $\Delta_{\mathrm{DDPG}}(S)$ to
$\Phi(d_+)$ under the lognormal density of $S_t$; integrate over time for
$e^{\mathrm{Total}}$ / $e_a^{\mathrm{Total}}$. Diagnosis: plot holdings vs $S$
at fixed $\tau$ (Figure 7 spirit).
"""
    )
)

cells.append(
    code(
        r"""
print(f"Training {N_MODELS} mini-DDPG agents ({N_EPISODES} eps each)…")
agents: list[MiniDDPG] = []
for m in range(N_MODELS):
    print(f"model {m+1}/{N_MODELS}")
    agents.append(train_agent(seed=1000 + 17 * m, n_episodes=N_EPISODES))
print("training done.")


def agent_delta(agent: MiniDDPG, S: float, tau: float) -> float:
    # Z ≈ BS call value along the comparison slice (paper uses Z^Δ)
    Z = float(bs_call(S, K_LAB, max(tau, 1e-12), R_LAB, SIG_LAB))
    return agent.act(S, tau, Z, explore=False)


def ensemble_delta(ag_list: list[MiniDDPG], S: float, tau: float, how: str) -> float:
    vals = np.array([agent_delta(a, S, tau) for a in ag_list], dtype=float)
    if how == "mean":
        return float(vals.mean())
    if how == "median":
        return float(np.median(vals))
    raise ValueError(how)


def total_errors(delta_fn, n_grid: int = 80, n_t: int | None = None):
    # Monte-Carlo proxy for eqs. (3)-(4)
    n_t = n_t or N_STEPS
    dt = T_LAB / n_t
    e_sum = 0.0
    ea_sum = 0.0
    for k in range(1, n_t + 1):
        t = k * dt
        tau = T_LAB - t
        # sample S_t ~ lognormal under Q
        z = RNG.standard_normal(n_grid)
        S = S0_LAB * np.exp((R_LAB - 0.5 * SIG_LAB**2) * t + SIG_LAB * np.sqrt(t) * z)
        d_bs = bs_delta(S, K_LAB, max(tau, 1e-12), R_LAB, SIG_LAB)
        d_hat = np.array([delta_fn(float(s), max(tau, 1e-12)) for s in S])
        e_sum += float(np.mean(d_bs - d_hat))
        ea_sum += float(np.mean(np.abs(d_bs - d_hat)))
    return dt * e_sum, dt * ea_sum


# Per-model totals (Table 2 spirit)
single_rows = []
for i, ag in enumerate(agents):
    e, ea = total_errors(lambda S, tau, a=ag: agent_delta(a, S, tau))
    single_rows.append({"model": i, "e_total": e, "ea_total": ea})
single_err = pd.DataFrame(single_rows)
print("Single-agent total errors (eqs 3–4 smoke):")
print(
    f"  e_total  mean={single_err['e_total'].mean():.3f} "
    f"var={single_err['e_total'].var(ddof=1):.3f}"
)
print(
    f"  ea_total mean={single_err['ea_total'].mean():.3f} "
    f"var={single_err['ea_total'].var(ddof=1):.3f}"
)
display(single_err.describe().T.round(4))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].hist(single_err["e_total"], bins=8, color="#1f4e79", edgecolor="k", alpha=0.85)
axes[0].set_title(r"histogram $e^{\mathrm{Total}}$ (100-model Fig.4 spirit)")
axes[1].hist(single_err["ea_total"], bins=8, color="#c45c26", edgecolor="k", alpha=0.85)
axes[1].set_title(r"histogram $e_a^{\mathrm{Total}}$")
fig.tight_layout()
show_fig(fig)

# Diagnosis cross-section at τ = 0.25 T
tau_diag = 0.25 * T_LAB
S_grid = np.linspace(60, 160, 81)
d_bs_c = bs_delta(S_grid, K_LAB, tau_diag, R_LAB, SIG_LAB)
fig, ax = plt.subplots(figsize=(9, 4))
for i, ag in enumerate(agents[: min(8, len(agents))]):
    d_i = [agent_delta(ag, float(s), tau_diag) for s in S_grid]
    ax.plot(S_grid, d_i, color="0.7", lw=0.8, alpha=0.7)
ax.plot(S_grid, d_bs_c, color="#1f4e79", lw=2.2, label=r"$\Delta_{BS}=\Phi(d_+)$")
d_avg = [ensemble_delta(agents, float(s), tau_diag, "mean") for s in S_grid]
d_med = [ensemble_delta(agents, float(s), tau_diag, "median") for s in S_grid]
ax.plot(S_grid, d_avg, color="#c45c26", lw=1.8, label="average-DDPG")
ax.plot(S_grid, d_med, color="#2a9d8f", lw=1.8, ls="--", label="median-DDPG")
ax.set_xlabel(r"$S$")
ax.set_ylabel("stock holding")
ax.set_title(fr"Diagnosis cross-section at $\tau={tau_diag:.2f}$ (Fig.7 / 12 spirit)")
ax.legend(fontsize=8)
fig.tight_layout()
show_fig(fig)
"""
    )
)

cells.append(
    md(
        r"""
## 5. Ensemble sweep (Tables 3–4) + path hedge errors (Table 5)

Average / median of the first $M$ fits; report $e_a^{\mathrm{Total}}$ and pathwise
mean / std of terminal replication error vs discrete BS delta.
"""
    )
)

cells.append(
    code(
        r"""
ens_rows = []
for M in ENSEMBLE_MS:
    subset = agents[:M]

    def d_mean(S, tau, _s=subset):
        return ensemble_delta(_s, S, tau, "mean")

    def d_med(S, tau, _s=subset):
        return ensemble_delta(_s, S, tau, "median")

    e_m, ea_m = total_errors(d_mean)
    e_d, ea_d = total_errors(d_med)
    ens_rows.append(
        {
            "M": M,
            "ea_avg": ea_m,
            "e_avg": e_m,
            "ea_med": ea_d,
            "e_med": e_d,
        }
    )
ens_tab = pd.DataFrame(ens_rows)
print("Ensemble errors vs M (Tables 3–4 spirit):")
display(ens_tab.round(4))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
axes[0].plot(ens_tab["M"], ens_tab["ea_avg"], "o-", label="avg $e_a$")
axes[0].plot(ens_tab["M"], ens_tab["ea_med"], "s--", label="med $e_a$")
axes[0].set_title(r"Absolute total error $e_a^{\mathrm{Total}}$")
axes[0].set_xlabel("M ensembled")
axes[0].legend(fontsize=8)
axes[1].plot(ens_tab["M"], ens_tab["e_avg"], "o-", label="avg $e$")
axes[1].plot(ens_tab["M"], ens_tab["e_med"], "s--", label="med $e$")
axes[1].set_title(r"Signed total error $e^{\mathrm{Total}}$")
axes[1].set_xlabel("M ensembled")
axes[1].legend(fontsize=8)
fig.suptitle("Ensemble improves accuracy / stability (paper Fig.9 spirit)", y=1.02)
fig.tight_layout()
show_fig(fig)

# Table 5: path errors for BS / avg / med on EVAL_PATHS
paths = gbm_paths(EVAL_PATHS, N_STEPS, S0_LAB, R_LAB, SIG_LAB, T_LAB, RNG)
subset = agents  # all M


def pnl_for(delta_builder):
    out = []
    for p in paths:
        out.append(
            discrete_hedge_pnl(
                p, K_LAB, R_LAB, SIG_LAB, T_LAB,
                lambda S, tau, db=delta_builder: db(S, tau),
            )
        )
    return np.asarray(out)


pnl_bs = pnl_for(lambda S, tau: float(bs_delta(S, K_LAB, tau, R_LAB, SIG_LAB)))
pnl_avg = pnl_for(lambda S, tau: ensemble_delta(subset, S, tau, "mean"))
pnl_med = pnl_for(lambda S, tau: ensemble_delta(subset, S, tau, "median"))
# also a single poorly identified agent
pnl_one = pnl_for(lambda S, tau: agent_delta(agents[0], S, tau))

tab5 = pd.DataFrame(
    [
        {"method": "BS delta", "mean_err": pnl_bs.mean(), "std_err": pnl_bs.std(ddof=1)},
        {"method": "single DDPG", "mean_err": pnl_one.mean(), "std_err": pnl_one.std(ddof=1)},
        {"method": "average DDPG", "mean_err": pnl_avg.mean(), "std_err": pnl_avg.std(ddof=1)},
        {"method": "median DDPG", "mean_err": pnl_med.mean(), "std_err": pnl_med.std(ddof=1)},
    ]
)
print("Path replication errors (Table 5 spirit):")
display(tab5.round(4))

fig, ax = plt.subplots(figsize=(9, 3.8))
for lab, arr, c in (
    ("BS", pnl_bs, "#1f4e79"),
    ("single", pnl_one, "0.55"),
    ("avg", pnl_avg, "#c45c26"),
    ("med", pnl_med, "#2a9d8f"),
):
    ax.hist(arr, bins=25, alpha=0.45, label=lab, color=c, density=True)
ax.set_title("Terminal wealth − payoff distributions")
ax.legend(fontsize=8)
fig.tight_layout()
show_fig(fig)
"""
    )
)

cells.append(
    md(
        r"""
## 6. BTCUSDT empirics — apply ensemble policy on `trades` path

Pin $\sigma,r$ from eapi (else trades RV). Rehedge an ATM call on the observed
1m (resampled) path with BS / single / average / median deltas. Incomplete-market
noise: expect all methods to leave residual P&L — the point is relative ranking
echoing the lab.
"""
    )
)

cells.append(
    code(
        r"""
# Build a manageable rehedge path from 1m trades (downsample to ~N_STEPS bars)
px = m1.astype(float).dropna()
stride = max(int(len(px) / max(N_STEPS, 8)), 1)
path_btc = px.iloc[::stride].to_numpy(dtype=float)
if len(path_btc) < 5:
    path_btc = px.to_numpy(dtype=float)
# keep at most N_STEPS+1 points from the *end* so S0≈latest regime
if len(path_btc) > N_STEPS + 1:
    path_btc = path_btc[-(N_STEPS + 1):]
# horizon ≈ span of the selected bars
idx = px.index[::stride]
if len(idx) > N_STEPS + 1:
    idx = idx[-(N_STEPS + 1):]
t0, t1 = idx[0], idx[-1]
T_btc = max((t1 - t0).total_seconds() / (365.25 * 24 * 3600), 1.0 / ANNUALIZE)
# prefer eapi option maturity if longer / meaningful
if eapi_ok and eapi_T is not None and eapi_T > T_btc:
    # still hedge on observed path length; keep T_btc as path span for discrete dt
    pass
K_btc = float(path_btc[0])  # ATM at path start
sig_h = float(sigma_btc)
r_h = float(r_btc)

print(
    f"BTC path: n={len(path_btc)} stride={stride} | "
    f"S0={path_btc[0]:,.2f} → ST={path_btc[-1]:,.2f} | "
    f"T≈{T_btc:.5f}y | σ={sig_h:.2%} | r={r_h:.4f}"
)


def scale_state_agent(ag: MiniDDPG, S: float, tau: float, S0_ref: float) -> float:
    # Map BTC spot into lab-trained agent's normalized coordinates.
    # train used S~100; scale S' = 100 * S/S0_ref, Z via BS on scaled world
    S_lab = S0_LAB * (S / S0_ref)
    K_lab = S0_LAB
    # time: use fraction of path remaining mapped to T_LAB
    Z = float(bs_call(S_lab, K_lab, max(tau, 1e-12), R_LAB, SIG_LAB))
    # temporarily override s_max consistent with scaled S
    old = ag.s_max
    ag.s_max = 1.5 * S0_LAB
    a = ag.act(S_lab, tau * (T_LAB / max(T_btc, 1e-12)), Z, explore=False)
    ag.s_max = old
    return float(np.clip(a, 0.0, 1.0))


def btc_delta_bs(S, tau):
    return float(bs_delta(S, K_btc, tau, r_h, sig_h))


def btc_delta_one(S, tau):
    return scale_state_agent(agents[0], S, tau, K_btc)


def btc_delta_avg(S, tau):
    return float(np.mean([scale_state_agent(a, S, tau, K_btc) for a in agents]))


def btc_delta_med(S, tau):
    return float(np.median([scale_state_agent(a, S, tau, K_btc) for a in agents]))


btc_rows = []
for name, fn in (
    ("BS delta", btc_delta_bs),
    ("single DDPG", btc_delta_one),
    ("average DDPG", btc_delta_avg),
    ("median DDPG", btc_delta_med),
):
    err = discrete_hedge_pnl(path_btc, K_btc, r_h, sig_h, T_btc, fn)
    btc_rows.append({"method": name, "terminal_pnl": err, "abs_err": abs(err)})
btc_tab = pd.DataFrame(btc_rows)
print("BTCUSDT path hedge P&L (wealth − payoff):")
display(btc_tab.round(4))

# Path + deltas over time
n = len(path_btc) - 1
dt = T_btc / n
taus = np.array([T_btc - i * dt for i in range(n + 1)])
d_bs_p = [btc_delta_bs(float(path_btc[i]), max(taus[i], 1e-12)) for i in range(n + 1)]
d_avg_p = [btc_delta_avg(float(path_btc[i]), max(taus[i], 1e-12)) for i in range(n + 1)]
d_med_p = [btc_delta_med(float(path_btc[i]), max(taus[i], 1e-12)) for i in range(n + 1)]

fig, axes = plt.subplots(2, 1, figsize=(10, 5.5), sharex=False)
axes[0].plot(path_btc, color="#1f4e79", lw=1.0)
axes[0].set_ylabel("BTCUSDT")
axes[0].set_title(f"Vision trades path (stride={stride}) + ATM K={K_btc:,.0f}")
axes[1].plot(d_bs_p, color="#1f4e79", lw=1.4, label="BS")
axes[1].plot(d_avg_p, color="#c45c26", lw=1.2, label="avg DDPG")
axes[1].plot(d_med_p, color="#2a9d8f", lw=1.2, ls="--", label="med DDPG")
axes[1].set_ylabel(r"$\Delta$")
axes[1].set_xlabel("rehedge index")
axes[1].legend(fontsize=8)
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
best_M = int(ens_tab.loc[ens_tab["ea_med"].idxmin(), "M"])
summary = {
    "paper": "Zhang–Assa–Kenyon (2021) Assessing reinforcement delta hedging — Focus+Extract",
    "symbol": SYMBOL,
    "prefer": "Vision trades",
    "lookback_days": LOOKBACK_DAYS,
    "lab_S0_K": S0_LAB,
    "lab_r": R_LAB,
    "lab_sigma": SIG_LAB,
    "N_steps": N_STEPS,
    "n_episodes": N_EPISODES,
    "n_models": N_MODELS,
    "single_ea_mean": float(single_err["ea_total"].mean()),
    "single_e_mean": float(single_err["e_total"].mean()),
    "ens_ea_med_M1": float(ens_tab.loc[ens_tab["M"] == 1, "ea_med"].iloc[0]),
    "ens_ea_med_best": float(ens_tab["ea_med"].min()),
    "ens_best_M": best_M,
    "tab5_bs_mean": float(tab5.loc[tab5["method"] == "BS delta", "mean_err"].iloc[0]),
    "tab5_avg_mean": float(tab5.loc[tab5["method"] == "average DDPG", "mean_err"].iloc[0]),
    "tab5_med_mean": float(tab5.loc[tab5["method"] == "median DDPG", "mean_err"].iloc[0]),
    "tab5_one_mean": float(tab5.loc[tab5["method"] == "single DDPG", "mean_err"].iloc[0]),
    "btc_S0": float(path_btc[0]),
    "btc_sigma": float(sig_h),
    "btc_sigma_src": eapi_src,
    "btc_r": float(r_h),
    "eapi_ok": bool(eapi_ok),
    "btc_pnl_bs": float(btc_tab.loc[btc_tab["method"] == "BS delta", "terminal_pnl"].iloc[0]),
    "btc_pnl_avg": float(btc_tab.loc[btc_tab["method"] == "average DDPG", "terminal_pnl"].iloc[0]),
    "btc_pnl_med": float(btc_tab.loc[btc_tab["method"] == "median DDPG", "terminal_pnl"].iloc[0]),
    "btc_pnl_one": float(btc_tab.loc[btc_tab["method"] == "single DDPG", "terminal_pnl"].iloc[0]),
    "tab6_mean_abs_N10": float(tab6.loc[tab6["N"] == 10, "mean_abs"].iloc[0])
    if (tab6["N"] == 10).any()
    else float(tab6["mean_abs"].iloc[0]),
    "tab6_mean_abs_Nmax": float(tab6["mean_abs"].iloc[-1]),
    "data_gap": (
        "numpy mini-DDPG ≪ Keras-RL 10k×100; smoke N/eps/M; "
        "BTC trades+eapi incomplete-market proxy for BS lab"
    ),
}

print("=== Zhang–Assa–Kenyon Focus+Extract summary ===")
for k, v in summary.items():
    if isinstance(v, float):
        print(f"  {k}: {v:.6g}" if abs(v) < 1e3 else f"  {k}: {v:,.4f}")
    else:
        print(f"  {k}: {v}")

print(
    f"\nFocus+Extract: single ea_mean={summary['single_ea_mean']:.3f}; "
    f"median ensemble ea {summary['ens_ea_med_M1']:.3f}→{summary['ens_ea_med_best']:.3f} "
    f"(best M={summary['ens_best_M']}); "
    f"lab path mean err BS/one/avg/med="
    f"{summary['tab5_bs_mean']:.3f}/"
    f"{summary['tab5_one_mean']:.3f}/"
    f"{summary['tab5_avg_mean']:.3f}/"
    f"{summary['tab5_med_mean']:.3f}; "
    f"BTC P&L BS/one/avg/med="
    f"{summary['btc_pnl_bs']:.2f}/"
    f"{summary['btc_pnl_one']:.2f}/"
    f"{summary['btc_pnl_avg']:.2f}/"
    f"{summary['btc_pnl_med']:.2f}; "
    f"σ={summary['btc_sigma']:.2%} ({summary['btc_sigma_src']})."
)
print("Done — Assessing Reinforcement Delta Hedging Focus+Extract smoke complete.")
"""
    )
)

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

OUT.write_text(json.dumps(nb, indent=1))
print(f"wrote {OUT} cells={len(cells)}")
