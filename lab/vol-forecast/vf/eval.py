"""Evaluation: QLIKE, lead-proxy loss, expanding OOS (numpy-first).

Extracted from LPS horse-race and KRR expanding-window patterns.
Contract naming: ``qlike(forecast, realized)`` (Patton-style).

Core math uses only numpy. Optional ``*_to_frame`` helpers import pandas
lazily for notebook convenience.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import numpy as np

__all__: list[str, ...] = (
    "expanding_oos",
    "lead_proxy_loss",
    "oos_to_frame",
    "qlike",
)

_EPS = 1e-12

_SKIP_META: frozenset[str] = frozenset(
    {"n_bars", "date", "H", "xi2", "omega2", "IV_sparse", "n"}
)


def _as_1d(a: Any) -> np.ndarray:
    if hasattr(a, "to_numpy"):
        arr = np.asarray(a.to_numpy(), dtype=float)
    else:
        arr = np.asarray(a, dtype=float)
    return np.ravel(arr)


def _estimates_to_dict(estimates: Mapping[str, Any] | Any) -> dict[str, np.ndarray]:
    """Boundary coerce: DataFrame / Mapping → ``dict[str, np.ndarray]``."""
    if isinstance(estimates, Mapping) and not hasattr(estimates, "columns"):
        return {str(k): _as_1d(v) for k, v in estimates.items()}

    # pandas DataFrame at the boundary
    if hasattr(estimates, "columns") and hasattr(estimates, "__getitem__"):
        out: dict[str, np.ndarray] = {}
        for col in estimates.columns:
            out[str(col)] = _as_1d(estimates[col])
        if "date" not in out and hasattr(estimates, "index"):
            idx = estimates.index
            try:
                out["date"] = np.asarray(idx, dtype="datetime64[ns]")
            except (TypeError, ValueError):
                pass
        return out

    raise TypeError(
        "estimates must be Mapping[str, array-like] or a pandas DataFrame"
    )


def qlike(forecast: np.ndarray | float | Any, realized: np.ndarray | float | Any) -> float:
    """Mean QLIKE loss: ``r/f - log(r/f) - 1`` over finite positive pairs.

    Parameters
    ----------
    forecast :
        Variance forecast (or measure treated as forecast).
    realized :
        Proxy / realized variance treated as the evaluation target.

    Notes
    -----
    Matches the Patton / LPS form used in
    ``Does_Anything_Beat_5Minute_RV.ipynb`` with ``theta=realized``,
    ``m=forecast``. Returns the **mean** over aligned observations
    (scalar), not an elementwise array.
    """
    f = _as_1d(forecast)
    r = _as_1d(realized)
    if f.shape != r.shape:
        raise ValueError(f"qlike shape mismatch: forecast {f.shape} vs realized {r.shape}")
    ok = np.isfinite(f) & np.isfinite(r) & (f > 0) & (r > 0)
    if not np.any(ok):
        return float("nan")
    f_ok = np.maximum(f[ok], _EPS)
    r_ok = np.maximum(r[ok], _EPS)
    loss = r_ok / f_ok - np.log(r_ok / f_ok) - 1.0
    return float(np.mean(loss))


def lead_proxy_loss(
    estimates: Mapping[str, np.ndarray] | Any,
    proxy_cols: list[str],
) -> dict[str, float]:
    """Patton-style mean QLIKE of each estimate column vs lead robust proxy.

    Builds ``proxy_t = mean(proxy_cols)_t`` and evaluation target
    ``theta_{t} = proxy_{t+1}`` (one-day lead). For every numeric estimate
    column (including members of ``proxy_cols``; excluding meta columns such
    as ``n_bars`` / bandwidth diagnostics), returns the **mean QLIKE over
    days** — one scalar per estimator column (dict keyed by column name).

    Typical Phase 1 proxy set: ``[\"RV_5\", \"MedRV_5\", \"TSRV_5\"]``.

    Parameters
    ----------
    estimates :
        ``dict[str, np.ndarray]`` from :func:`vf.panel.daily_measure_panel`,
        or a pandas DataFrame at the boundary (converted immediately).
    proxy_cols :
        Column names averaged into the robust consensus proxy.
    """
    cols = _estimates_to_dict(estimates)
    missing = [c for c in proxy_cols if c not in cols]
    if missing:
        raise KeyError(f"proxy_cols missing from estimates: {missing}")

    proxy_stack = np.column_stack([_as_1d(cols[c]) for c in proxy_cols])
    proxy = np.nanmean(proxy_stack, axis=1)
    target = np.full_like(proxy, np.nan, dtype=float)
    target[:-1] = proxy[1:]

    est_cols = [
        c
        for c, arr in cols.items()
        if c not in _SKIP_META and np.asarray(arr).dtype.kind in "iufc"
    ]

    rows: dict[str, float] = {}
    for col in est_cols:
        m = _as_1d(cols[col])
        ok = np.isfinite(m) & np.isfinite(target)
        if not np.any(ok):
            rows[col] = float("nan")
            continue
        rows[col] = qlike(m[ok], target[ok])

    return dict(sorted(rows.items(), key=lambda kv: (np.nan_to_num(kv[1], nan=np.inf), kv[0])))


def expanding_oos(
    y: np.ndarray | Any,
    X: np.ndarray | Any,
    model_factory: Callable[[], Any],
    min_train: int,
) -> dict[str, np.ndarray]:
    """Chronological expanding-window OOS predictions (numpy dict).

    For each time ``t`` in ``[min_train, n)``, fit ``model_factory()`` on
    ``X[:t], y[:t]`` and predict ``X[t]``.

    Returns
    -------
    dict with keys
        ``y_true``, ``y_hat``, ``resid`` (length ``n``; leading
        ``min_train`` of ``y_hat`` / ``resid`` are NaN), plus scalar
        summary arrays ``mse``, ``mae``, ``qlike``, ``n_oos`` (length-1)
        when at least one OOS point is finite.
    """
    y_arr = _as_1d(y)
    X_arr = np.asarray(X, dtype=float)
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(-1, 1)
    n = len(y_arr)
    if len(X_arr) != n:
        raise ValueError(f"X/y length mismatch: {len(X_arr)} vs {n}")
    if min_train < 1 or min_train >= n:
        raise ValueError(f"min_train must be in [1, n-1]; got {min_train} with n={n}")

    y_hat = np.full(n, np.nan, dtype=float)
    for t in range(min_train, n):
        model = model_factory()
        model.fit(X_arr[:t], y_arr[:t])
        pred = model.predict(X_arr[t : t + 1])
        y_hat[t] = float(np.asarray(pred, dtype=float).ravel()[0])

    resid = y_arr - y_hat
    out: dict[str, np.ndarray] = {
        "y_true": y_arr,
        "y_hat": y_hat,
        "resid": resid,
    }

    oos_mask = np.arange(n) >= min_train
    oos_mask &= np.isfinite(y_hat) & np.isfinite(y_arr)
    if np.any(oos_mask):
        r_oos = resid[oos_mask]
        out["mse"] = np.asarray([float(np.mean(np.square(r_oos)))], dtype=float)
        out["mae"] = np.asarray([float(np.mean(np.abs(r_oos)))], dtype=float)
        out["qlike"] = np.asarray(
            [qlike(y_hat[oos_mask], y_arr[oos_mask])],
            dtype=float,
        )
        out["n_oos"] = np.asarray([int(np.count_nonzero(oos_mask))], dtype=np.int64)
    return out


def oos_to_frame(oos: Mapping[str, np.ndarray], index: Any | None = None):
    """Notebook helper: OOS dict → ``pd.DataFrame`` (path columns only)."""
    import pandas as pd

    path_keys = ("y_true", "y_hat", "resid")
    data = {k: np.asarray(oos[k]) for k in path_keys if k in oos}
    n = len(next(iter(data.values())))
    idx = index if index is not None else pd.RangeIndex(n)
    frame = pd.DataFrame(data, index=idx)
    for key in ("mse", "mae", "qlike", "n_oos"):
        if key in oos:
            frame.attrs[key] = float(np.asarray(oos[key]).ravel()[0])
    return frame
