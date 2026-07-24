"""Forecast models: HAR / AR design, OLS HAR, ridge, and kernel ridge.

Extracted from ``papers/vol-forecast/Forecasting_RV_Kernel_Ridge.ipynb``
(``design_har``, ``design_ar``, ``fit_predict`` with LinearRegression /
Ridge / KernelRidge; LeBaron 2018 SSRN 3229272; Corsi HAR).

Numpy-first: ``har_design`` / ``ar_design`` return ``(X, y, index)`` as
ndarrays. Fitters return sklearn estimators with ``.predict``. Use
unfitted sklearn constructors (or thin factories below) with
:func:`vf.eval.expanding_oos`.

Wavelet / CWZ / nonlinear-HAR extras are deferred (Batch 4).
"""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import LinearRegression, Ridge

from vf.features import HAR_MONTH, HAR_WEEK, ar_lags, har_lags

__all__: list[str, ...] = (
    "ar_design",
    "ar_model_factory",
    "fit_har",
    "fit_krr",
    "fit_ridge",
    "har_design",
    "har_model_factory",
    "krr_model_factory",
    "ridge_model_factory",
)

# Notebook defaults (Forecasting_RV_Kernel_Ridge.ipynb)
RIDGE_ALPHA: float = 3.0
KRR_ALPHA: float = 0.1
KRR_GAMMA: float = 0.05


def _as_1d(rv: np.ndarray | object) -> np.ndarray:
    if hasattr(rv, "to_numpy"):
        arr = np.asarray(rv.to_numpy(), dtype=float)
    else:
        arr = np.asarray(rv, dtype=float)
    return np.ravel(arr)


def _align_dates(
    dates: np.ndarray | object | None,
    n: int,
) -> np.ndarray:
    """Aligned index length ``n``: datetime64[ns] if given, else int64 positions."""
    if dates is None:
        return np.arange(n, dtype=np.int64)
    if hasattr(dates, "to_numpy"):
        raw = dates.to_numpy()
    else:
        raw = np.asarray(dates)
    if len(raw) != n:
        raise ValueError(f"dates length {len(raw)} != rv length {n}")
    try:
        return np.asarray(raw, dtype="datetime64[ns]")
    except (TypeError, ValueError):
        return np.asarray(raw)


def _lead_design(
    X_full: np.ndarray,
    rv: np.ndarray,
    dates: np.ndarray | object | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Drop incomplete lags and build one-step-ahead target ``y[t] = rv[t+1]``."""
    n = len(rv)
    if X_full.shape[0] != n:
        raise ValueError(f"feature rows {X_full.shape[0]} != rv length {n}")
    if n < 2:
        empty_x = np.empty((0, X_full.shape[1]), dtype=float)
        return empty_x, np.empty(0, dtype=float), _align_dates(dates, n)[:0]

    y_lead = np.full(n, np.nan, dtype=float)
    y_lead[:-1] = rv[1:]
    idx = _align_dates(dates, n)
    ok = np.isfinite(y_lead) & np.all(np.isfinite(X_full), axis=1)
    return X_full[ok], y_lead[ok], idx[ok]


def har_design(
    rv: np.ndarray | object,
    dates: np.ndarray | object | None = None,
    *,
    week: int = HAR_WEEK,
    month: int = HAR_MONTH,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """HAR design matrix, next-day target, and aligned index.

    Builds Corsi-style features
    ``X_t = [RV_t^{(d)}, RV_t^{(w)}, RV_t^{(m)}]`` and target
    ``y_t = RV_{t+1}`` (notebook ``design_har`` / lead of daily RV).
    Rows with incomplete weekly/monthly windows or missing lead are dropped.

    Parameters
    ----------
    rv :
        Daily QV / RV series (caller may pass ``log(RV)`` if desired).
    dates :
        Optional length-``n`` datetime index; if omitted, integer positions
        into the original series are returned.
    week, month :
        HAR window lengths (default 5 / 22).

    Returns
    -------
    X, y, index
        ``X`` shape ``(n_valid, 3)``, ``y`` shape ``(n_valid,)``,
        ``index`` shape ``(n_valid,)`` (datetime64[ns] or int64).
    """
    x = _as_1d(rv)
    X_full = har_lags(x, week=week, month=month)
    return _lead_design(X_full, x, dates)


def ar_design(
    rv: np.ndarray | object,
    dates: np.ndarray | object | None = None,
    *,
    order: int = 1,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """AR(p) design matrix, next-day target, and aligned index.

    Default ``order=1`` matches notebook ``design_ar``:
    ``X_t = [RV_t]``, ``y_t = RV_{t+1}``.
    """
    x = _as_1d(rv)
    X_full = ar_lags(x, order=order)
    return _lead_design(X_full, x, dates)


def fit_har(X: np.ndarray, y: np.ndarray) -> LinearRegression:
    """Fit linear HAR / AR OLS (sklearn ``LinearRegression``; notebook HAR/AR1).

    Returns a fitted estimator with ``.predict(X)``. For expanding OOS, prefer
    :func:`har_model_factory` (unfitted) with :func:`vf.eval.expanding_oos`.
    """
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float).ravel()
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(-1, 1)
    return LinearRegression().fit(X_arr, y_arr)


def fit_ridge(
    X: np.ndarray,
    y: np.ndarray,
    *,
    alpha: float = RIDGE_ALPHA,
    **kwargs: Any,
) -> Ridge:
    """Fit linear ridge (notebook default ``alpha=3.0``; LeBaron ridge horse race).

    Extra ``kwargs`` are forwarded to ``sklearn.linear_model.Ridge``.
    """
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float).ravel()
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(-1, 1)
    return Ridge(alpha=alpha, **kwargs).fit(X_arr, y_arr)


def fit_krr(
    X: np.ndarray,
    y: np.ndarray,
    *,
    alpha: float = KRR_ALPHA,
    gamma: float = KRR_GAMMA,
    kernel: str = "rbf",
    **kwargs: Any,
) -> KernelRidge:
    """Fit kernel ridge regression (notebook RBF defaults ``α=0.1``, ``γ=0.05``).

    Paper: LeBaron (2018), *Forecasting Realized Volatility with Kernel Ridge
    Regression* (SSRN 3229272). Extra ``kwargs`` go to ``KernelRidge``.
    """
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float).ravel()
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(-1, 1)
    return KernelRidge(alpha=alpha, kernel=kernel, gamma=gamma, **kwargs).fit(
        X_arr, y_arr
    )


def har_model_factory() -> LinearRegression:
    """Unfitted OLS estimator for :func:`vf.eval.expanding_oos` (HAR / AR)."""
    return LinearRegression()


def ar_model_factory() -> LinearRegression:
    """Alias of :func:`har_model_factory` (same OLS; design matrix differs)."""
    return LinearRegression()


def ridge_model_factory(*, alpha: float = RIDGE_ALPHA, **kwargs: Any) -> Ridge:
    """Unfitted ridge for :func:`vf.eval.expanding_oos`."""
    return Ridge(alpha=alpha, **kwargs)


def krr_model_factory(
    *,
    alpha: float = KRR_ALPHA,
    gamma: float = KRR_GAMMA,
    kernel: str = "rbf",
    **kwargs: Any,
) -> KernelRidge:
    """Unfitted KRR for :func:`vf.eval.expanding_oos`."""
    return KernelRidge(alpha=alpha, kernel=kernel, gamma=gamma, **kwargs)
