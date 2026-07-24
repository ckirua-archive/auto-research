"""Parzen realized kernel and bandwidth helpers (BNHLS).

Extracted from ``papers/vol-forecast/Realized_Kernel.ipynb`` and
``papers/vol-forecast/RKernels_Recommend.ipynb``.

Paper refs
----------
Barndorff-Nielsen, Hansen, Lunde & Shephard (2008/2009), *Realised Kernels
in Practice* / Econometrics Journal — non-negative RK

.. math::

    K(X)=\\sum_{h=-H}^{H} k\\!\\left(\\frac{h}{H+1}\\right)\\gamma_h,
    \\qquad
    \\gamma_h=\\sum_{j=|h|+1}^{n} x_j x_{j-|h|}

with Parzen kernel :math:`k` and bandwidth
:math:`\\hat H^*=c^*\\hat\\xi^{4/5}n^{3/5}`, :math:`c^*=3.5134`.

Returns **float QV (variance)** on natural log-prices (no notebook
``LOGP_SCALE``). Pass ``H`` explicitly for reproducible measure races.
"""

from __future__ import annotations

import numpy as np

__all__: list[str, ...] = (
    "PARZEN_C_STAR",
    "DEFAULT_SPARSE_STEPS",
    "DEFAULT_NOISE_Q",
    "DEFAULT_JITTER_M",
    "parzen_k",
    "jitter_log_prices",
    "realized_autocov",
    "estimate_omega2",
    "subsampled_rv_sparse",
    "xi_hat",
    "bandwidth_hstar",
    "choose_bandwidth",
    "realized_kernel_parzen",
)

# BNHLS 2008b Parzen constant for H* = c* xi^{4/5} n^{3/5}
PARZEN_C_STAR: float = 3.5134

# Defaults assume lab UHF grid of 5s bars (matches notebook GRID_SECONDS=5):
# 20-min sparse IV pilot → 240 steps; 2-min noise gap → q=24.
DEFAULT_SPARSE_STEPS: int = 240
DEFAULT_NOISE_Q: int = 24
DEFAULT_JITTER_M: int = 2  # Realized_Kernel.ipynb empirical end-point average


def parzen_k(x: np.ndarray | float) -> np.ndarray:
    """Parzen kernel weight (even; evaluate on |x|). Non-negative; k'(0)=k'(1)=0."""
    ax = np.abs(np.asarray(x, dtype=float))
    out = np.zeros_like(ax, dtype=float)
    m1 = ax <= 0.5
    m2 = (ax > 0.5) & (ax <= 1.0)
    out[m1] = 1.0 - 6.0 * ax[m1] ** 2 + 6.0 * ax[m1] ** 3
    out[m2] = 2.0 * (1.0 - ax[m2]) ** 3
    return out


def jitter_log_prices(p: np.ndarray, m: int = DEFAULT_JITTER_M) -> np.ndarray:
    """BNHLS end-effect fix: replace endpoints by local averages of ``m`` prices.

    For ``m <= 1`` the path is returned unchanged.
    """
    p = np.asarray(p, dtype=float)
    if m <= 1 or len(p) < 2 * m + 1:
        return p
    x0 = float(np.mean(p[:m]))
    xn = float(np.mean(p[-m:]))
    middle = p[m : len(p) - m]
    return np.concatenate([[x0], middle, [xn]])


def realized_autocov(returns: np.ndarray, h: int) -> float:
    """Realised autocovariance lag ``h``: ``sum_j x_j x_{j-|h|}``."""
    ah = abs(int(h))
    n = len(returns)
    if ah >= n:
        return 0.0
    return float(np.dot(returns[ah:], returns[: n - ah]))


def _rv_grid(y: np.ndarray, k: int, offset: int = 0) -> float:
    idx = np.arange(offset, len(y), k)
    if len(idx) < 2:
        return float("nan")
    dy = np.diff(y[idx])
    return float(np.sum(dy * dy))


def subsampled_rv_sparse(y: np.ndarray, sparse_steps: int) -> float:
    """Subsample-averaged sparse RV used as IV̂ pilot (paper: ~20 minutes)."""
    k = max(int(sparse_steps), 1)
    vals = [_rv_grid(y, k, j) for j in range(k)]
    return float(np.nanmean(np.asarray(vals, dtype=float)))


def estimate_omega2(y: np.ndarray, q: int) -> float:
    """Noise variance ω̂² = avg_i RV_dense^{(i)} / (2 n^{(i)}) on every-q-th obs.

    Flat (exact-zero) increments are dropped from ``n^{(i)}`` as in BNHLS §2.1.
    """
    q = max(int(q), 1)
    estimates: list[float] = []
    for i in range(q):
        idx = np.arange(i, len(y), q)
        if len(idx) < 2:
            continue
        dy = np.diff(y[idx])
        dy = dy[dy != 0.0]
        n_i = len(dy)
        if n_i == 0:
            continue
        rv_i = float(np.sum(dy * dy))
        estimates.append(rv_i / (2.0 * n_i))
    if not estimates:
        return float("nan")
    return float(np.mean(estimates))


def xi_hat(omega2: float, iv: float) -> float:
    """Noise-to-signal ratio ξ̂ = √(ω̂² / IV̂)."""
    if not np.isfinite(omega2) or not np.isfinite(iv) or iv <= 0 or omega2 < 0:
        return float("nan")
    return float(np.sqrt(omega2 / iv))


def bandwidth_hstar(
    n: int,
    xi: float,
    c_star: float = PARZEN_C_STAR,
    alpha: float = 0.6,
) -> float:
    """Preferred bandwidth :math:`H^*=c^*\\xi^{4/5}n^{\\alpha}` with ``alpha=3/5``.

    Returns NaN if ``xi`` / ``c_star`` / ``n`` are not usable.
    """
    if not np.isfinite(xi) or xi < 0 or n <= 1 or not np.isfinite(c_star):
        return float("nan")
    return float(c_star * (xi ** 0.8) * (n ** alpha))


def choose_bandwidth(
    y: np.ndarray,
    *,
    sparse_steps: int = DEFAULT_SPARSE_STEPS,
    noise_q: int = DEFAULT_NOISE_Q,
    c_star: float = PARZEN_C_STAR,
) -> dict[str, float]:
    """Plug-in Parzen bandwidth from sparse IV̂ and ω̂² (Realized_Kernel.ipynb).

    Heuristic (BNHLS §2.1 / Lunde slides)::

        Ĥ* = c* ξ̂^{4/5} n^{3/5},  c*=3.5134 (Parzen),
        ξ̂² = ω̂² / IV̂_sparse.

    Defaults ``sparse_steps=240``, ``noise_q=24`` assume a **5s** UHF grid
    (20-min IV pilot, 2-min noise gap). If the plug-in fails, falls back to
    ``round(c* n^{3/5})``.

    Returns
    -------
    dict with keys ``H``, ``xi``, ``xi2``, ``omega2``, ``IV_sparse``, ``n``.
    """
    y = np.asarray(y, dtype=float)
    n = len(y) - 1
    out: dict[str, float] = {
        "H": float("nan"),
        "xi": float("nan"),
        "xi2": float("nan"),
        "omega2": float("nan"),
        "IV_sparse": float("nan"),
        "n": float(n),
    }
    if n < int(sparse_steps) + 2:
        return out

    iv_hat = subsampled_rv_sparse(y, sparse_steps)
    omega2 = estimate_omega2(y, noise_q)
    out["IV_sparse"] = float(iv_hat) if np.isfinite(iv_hat) else float("nan")
    out["omega2"] = float(omega2) if np.isfinite(omega2) else float("nan")

    xi = xi_hat(omega2, iv_hat)
    if not np.isfinite(xi):
        H = max(int(round(c_star * (n ** 0.6))), 1)
        out["H"] = float(H)
        return out

    xi2 = float(omega2 / iv_hat)
    H_f = bandwidth_hstar(n, xi, c_star=c_star)
    H = int(max(round(H_f), 0)) if np.isfinite(H_f) else 0
    out.update({"H": float(H), "xi": float(xi), "xi2": xi2})
    return out


def _returns_from_logp(
    y: np.ndarray,
    jitter_m: int,
    *,
    drop_zero: bool = True,
) -> np.ndarray:
    p = jitter_log_prices(np.asarray(y, dtype=float), jitter_m)
    x = np.diff(p)
    if drop_zero:
        x = x[x != 0.0]
    return x


def realized_kernel_parzen(
    y: np.ndarray | object,
    H: int | None = None,
    *,
    jitter_m: int = DEFAULT_JITTER_M,
    sparse_steps: int = DEFAULT_SPARSE_STEPS,
    noise_q: int = DEFAULT_NOISE_Q,
) -> float:
    """Parzen realized kernel QV for one UTC-day log-price path ``y``.

    Estimator (even kernel)::

        K = γ_0 + 2 Σ_{h=1}^H k(h/(H+1)) γ_h

    Parameters
    ----------
    y :
        1-d natural log-prices for one day (``np.ndarray`` / array-like).
    H :
        Bandwidth. **Pass explicitly for reproducible races.** If ``None``,
        uses the documented plug-in
        :math:`H ∝ \\hat\\xi^{4/5} n^{3/5}` via :func:`choose_bandwidth`
        (defaults assume 5s grid: 20-min sparse IV, 2-min noise ``q``).
    jitter_m :
        End-point local average length (BNHLS; notebook default 2).
    sparse_steps, noise_q :
        Bandwidth-heuristic grid steps (ignored when ``H`` is given).

    Returns
    -------
    float
        Realized kernel quadratic variation (not annualized).
    """
    if hasattr(y, "to_numpy"):
        y_arr = np.asarray(y.to_numpy(), dtype=float).reshape(-1)
    else:
        y_arr = np.asarray(y, dtype=float).reshape(-1)
    if y_arr.size < 3:
        return float("nan")

    if H is None:
        bw = choose_bandwidth(
            y_arr,
            sparse_steps=sparse_steps,
            noise_q=noise_q,
        )
        H_use = int(bw["H"]) if np.isfinite(bw["H"]) else 0
    else:
        H_use = int(H)

    x = _returns_from_logp(y_arr, jitter_m, drop_zero=True)
    if len(x) < 2:
        return float("nan")

    H_use = int(max(H_use, 0))
    H_use = int(min(H_use, len(x) - 1))

    g0 = realized_autocov(x, 0)
    if H_use == 0:
        return g0
    acc = g0
    for h in range(1, H_use + 1):
        w = float(np.asarray(parzen_k(h / (H_use + 1.0))).reshape(-1)[0])
        if w == 0.0:
            continue
        acc += 2.0 * w * realized_autocov(x, h)
    return float(acc)
