"""Realized variance family: RV, subsampled RV, TSRV, MedRV, BPV, TRV.

Extracted from:
- ``papers/vol-forecast/Does_Anything_Beat_5Minute_RV.ipynb`` (LPS toolkit)
- ``papers/vol-forecast/15_TwoScaleRV.ipynb`` (TSRV / noise variance)

All public measure functions return **float QV (variance)**, not annualized vol.
"""

from __future__ import annotations

import numpy as np

__all__: list[str, ...] = (
    "rv",
    "rv_subsampled",
    "rv_ac1",
    "noise_variance",
    "tsrv",
    "medrv",
    "bpv",
    "trv",
)


def _as_1d(y: np.ndarray | object) -> np.ndarray:
    """Coerce log-price path to a 1-d float ndarray (array-like / .to_numpy)."""
    if hasattr(y, "to_numpy"):
        arr = np.asarray(y.to_numpy(), dtype=float)
    else:
        arr = np.asarray(y, dtype=float)
    if arr.ndim != 1:
        arr = np.ravel(arr)
    return arr


def _grid_returns(y: np.ndarray, kn: int, offset: int = 0) -> np.ndarray:
    """Coarse log-returns on a staggered grid with step ``kn``."""
    idx = np.arange(offset, len(y), kn)
    if len(idx) < 2:
        return np.array([], dtype=float)
    return np.diff(y[idx])


def _rv_grid(y: np.ndarray, kn: int, offset: int = 0) -> float:
    """Single-grid RV (notebook ``rv_grid`` / ``realized_variance_grid``)."""
    r = _grid_returns(y, kn, offset)
    if r.size == 0:
        return float("nan")
    return float(np.sum(r * r))


def rv(y: np.ndarray | object, kn: int) -> float:
    """Realized variance on grid step ``kn``.

    LPS / classic calendar-time RV:
    ``RV = sum_i (Y_{i kn} - Y_{(i-1) kn})^2``.

    Source: ``Does_Anything_Beat_5Minute_RV.ipynb`` (``rv_grid``).
    """
    return _rv_grid(_as_1d(y), int(kn), offset=0)


def rv_subsampled(y: np.ndarray | object, kn: int, max_partitions: int = 10) -> float:
    """Subsample-averaged RV at lag ``kn``.

    Average of up to ``min(kn, max_partitions)`` staggered single-grid RVs
    (LPS / Zhang et al. “second-best”; paper caps partitions at 10).

    Source: ``Does_Anything_Beat_5Minute_RV.ipynb`` (``rv_subsampled``).
    """
    kn_i = int(kn)
    n_part = min(kn_i, int(max_partitions))
    if n_part < 1:
        return float("nan")
    y_arr = _as_1d(y)
    vals = [_rv_grid(y_arr, kn_i, j) for j in range(n_part)]
    return float(np.nanmean(np.asarray(vals, dtype=float)))


def rv_ac1(y: np.ndarray | object, kn: int) -> float:
    """First-order autocovariance-adjusted RV (Zhou / Hansen–Lunde).

    ``RVac1 = sum r_i^2 + 2 sum r_i r_{i-1}`` on the ``kn`` grid.

    Source: ``Does_Anything_Beat_5Minute_RV.ipynb`` (``rv_ac1``).
    """
    r = _grid_returns(_as_1d(y), int(kn), offset=0)
    if r.size < 2:
        return float("nan")
    return float(np.sum(r * r) + 2.0 * np.sum(r[1:] * r[:-1]))


def noise_variance(y: np.ndarray | object) -> float:
    """Microstructure noise variance from finest increments.

    Tauchen / Aït-Sahalia–Jacod lecture eq. (8)::

        σ̂_χ² = (1 / (2n)) * sum_{j=1}^n (Y_j - Y_{j-1})²

    Source: ``15_TwoScaleRV.ipynb`` (``noise_variance``).
    """
    dy = np.diff(_as_1d(y))
    n = len(dy)
    if n == 0:
        return float("nan")
    return float(0.5 * np.sum(dy * dy) / n)


def tsrv(y: np.ndarray | object, kn: int) -> float:
    """Two-scale realized variance (noise-debiased).

    Tauchen / Aït-Sahalia–Jacod lecture eq. (9)::

        RV^{subave} = (1/kn) * sum_{j=0}^{kn-1} RV_j
        RV^{TSRV}   = RV^{subave} - (2n / kn) * σ̂_χ²

    where ``n = len(y) - 1`` finest increments. Returns float QV (not a dict).

    Source: ``15_TwoScaleRV.ipynb`` (``tsrv`` / ``noise_variance``).
    Uses the full ``kn``-grid subsample average (not the LPS max-10 cap).
    """
    kn_i = int(kn)
    if kn_i < 1:
        raise ValueError("kn must be >= 1")
    y_arr = _as_1d(y)
    n = len(y_arr) - 1
    if n < 2:
        return float("nan")
    rvs = np.array([_rv_grid(y_arr, kn_i, j) for j in range(kn_i)], dtype=float)
    subave = float(np.nanmean(rvs))
    sig2 = noise_variance(y_arr)
    bias = (2.0 * n / kn_i) * sig2
    return float(subave - bias)


def medrv(y: np.ndarray | object, kn: int) -> float:
    """Median realized variance (jump-robust).

    Andersen–Dobrev–Schaumburg MedRV on ``kn``-grid returns::

        MedRV = (π / (6 - 4√3 + π)) * sum_i median(|r_i|, |r_{i+1}|, |r_{i+2}|)²

    Source: ``Does_Anything_Beat_5Minute_RV.ipynb`` (``medrv``).
    """
    r = _grid_returns(_as_1d(y), int(kn), offset=0)
    if r.size < 3:
        return float("nan")
    abs_r = np.abs(r)
    m = np.array(
        [np.median(abs_r[i : i + 3]) for i in range(len(abs_r) - 2)],
        dtype=float,
    )
    const = np.pi / (6.0 - 4.0 * np.sqrt(3.0) + np.pi)
    return float(const * np.sum(m * m))


def bpv(y: np.ndarray | object, kn: int) -> float:
    """Bipower variation (jump-robust).

    Barndorff-Nielsen–Shephard::

        BPV = μ₁⁻² * sum_i |r_i| |r_{i-1}|,   μ₁ = √(2/π)

    Source: ``Does_Anything_Beat_5Minute_RV.ipynb`` (``bpv_fixed``).
    """
    r = _grid_returns(_as_1d(y), int(kn), offset=0)
    if r.size < 2:
        return float("nan")
    mu1 = np.sqrt(2.0 / np.pi)
    return float(np.sum(np.abs(r[1:]) * np.abs(r[:-1])) / (mu1**2))


def trv(y: np.ndarray | object, kn: int, threshold_mult: float = 3.0) -> float:
    """Truncated / threshold realized variance (jump-robust).

    Drop returns with ``|r| > c * sqrt(BPV / n)``; ``c = threshold_mult`` (default 3).
    If nothing is kept, falls back to full RV on the grid.

    Source: ``Does_Anything_Beat_5Minute_RV.ipynb`` (``trv``).
    """
    kn_i = int(kn)
    y_arr = _as_1d(y)
    r = _grid_returns(y_arr, kn_i, offset=0)
    if r.size < 2:
        return float("nan")
    bv = bpv(y_arr, kn_i)
    n = r.size
    thr = threshold_mult * np.sqrt(max(bv, 0.0) / n)
    keep = np.abs(r) <= thr
    if not np.any(keep):
        return float(np.sum(r * r))
    return float(np.sum(r[keep] ** 2))
