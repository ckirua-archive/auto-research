"""Forecast features: HAR lag aggregates and AR lags (numpy-first).

Extracted from ``papers/vol-forecast/Forecasting_RV_Kernel_Ridge.ipynb``
(LeBaron 2018 / Corsi HAR aggregates ``RV1``, ``RV5``, ``RV22``).

Jump-share / PDV features are deferred (Batch 4). Core path is numpy only;
optional ``*_to_frame`` helpers import pandas lazily for notebooks.
"""

from __future__ import annotations

from typing import Any

import numpy as np

__all__: list[str, ...] = (
    "ar_lags",
    "har_lags",
    "har_lags_to_frame",
)

# Corsi / LeBaron notebook defaults
HAR_WEEK: int = 5
HAR_MONTH: int = 22


def _as_1d(rv: np.ndarray | object) -> np.ndarray:
    """Coerce daily RV / measure series to a 1-d float ndarray."""
    if hasattr(rv, "to_numpy"):
        arr = np.asarray(rv.to_numpy(), dtype=float)
    else:
        arr = np.asarray(rv, dtype=float)
    return np.ravel(arr)


def _rolling_mean(x: np.ndarray, window: int) -> np.ndarray:
    """Trailing rolling mean; first ``window - 1`` entries are NaN."""
    n = len(x)
    out = np.full(n, np.nan, dtype=float)
    if window < 1:
        raise ValueError(f"window must be >= 1; got {window}")
    if n < window:
        return out
    csum = np.cumsum(np.where(np.isfinite(x), x, 0.0), dtype=float)
    ccount = np.cumsum(np.isfinite(x).astype(float), dtype=float)
    end = csum[window - 1 :]
    start = np.concatenate(([0.0], csum[: n - window]))
    end_c = ccount[window - 1 :]
    start_c = np.concatenate(([0.0], ccount[: n - window]))
    count = end_c - start_c
    total = end - start
    ok = count == float(window)
    vals = np.full(n - window + 1, np.nan, dtype=float)
    vals[ok] = total[ok] / window
    out[window - 1 :] = vals
    return out


def har_lags(
    rv: np.ndarray | object,
    *,
    week: int = HAR_WEEK,
    month: int = HAR_MONTH,
) -> np.ndarray:
    """HAR daily / weekly / monthly lag aggregates (Corsi; LeBaron §2).

    Parameters
    ----------
    rv :
        Daily realized-variance (or other QV) series, length ``n``.
    week, month :
        Window lengths for weekly / monthly averages (notebook: 5 / 22).

    Returns
    -------
    np.ndarray, shape ``(n, 3)``
        Columns ``[rv_d, rv_w, rv_m]`` where

        - ``rv_d = RV_t``
        - ``rv_w = (1/week) Σ_{j=0}^{week-1} RV_{t-j}``
        - ``rv_m = (1/month) Σ_{j=0}^{month-1} RV_{t-j}``

        Rows with an incomplete window are NaN (first ``month - 1`` rows
        for the monthly column when ``month >= week``).
    """
    x = _as_1d(rv)
    if week < 1 or month < 1:
        raise ValueError(f"week/month must be >= 1; got week={week}, month={month}")
    if week > month:
        raise ValueError(f"week ({week}) should be <= month ({month})")
    rv_d = x.copy()
    rv_w = _rolling_mean(x, week)
    rv_m = _rolling_mean(x, month)
    return np.column_stack([rv_d, rv_w, rv_m])


def ar_lags(
    rv: np.ndarray | object,
    *,
    order: int = 1,
) -> np.ndarray:
    """AR lag matrix for a daily series (Phase 1 default: AR(1)).

    Parameters
    ----------
    rv :
        Daily series, length ``n``.
    order :
        Number of lagged columns (``order=1`` → column ``RV_t``).

    Returns
    -------
    np.ndarray, shape ``(n, order)``
        Column ``j`` is ``RV_{t-j}`` for ``j = 0 .. order-1`` (so column 0
        is the contemporaneous level, matching the notebook ``design_ar``
        feature ``rv1``). Leading rows that lack history are NaN.
    """
    x = _as_1d(rv)
    if order < 1:
        raise ValueError(f"order must be >= 1; got {order}")
    n = len(x)
    out = np.full((n, order), np.nan, dtype=float)
    for j in range(order):
        out[j:, j] = x[: n - j]
    return out


def har_lags_to_frame(
    lags: np.ndarray,
    index: Any | None = None,
    *,
    columns: tuple[str, ...] = ("rv_d", "rv_w", "rv_m"),
):
    """Notebook helper: HAR lag matrix → ``pd.DataFrame`` (lazy pandas)."""
    import pandas as pd

    arr = np.asarray(lags, dtype=float)
    if arr.ndim != 2:
        raise ValueError(f"lags must be 2-d; got shape {arr.shape}")
    if len(columns) != arr.shape[1]:
        raise ValueError(
            f"columns length {len(columns)} != n_features {arr.shape[1]}"
        )
    idx = index if index is not None else pd.RangeIndex(arr.shape[0])
    return pd.DataFrame(arr, index=idx, columns=list(columns))
