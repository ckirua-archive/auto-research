"""Day-level measure panel builder (numpy-first).

Uses public estimator names from ``vf.measures`` / ``vf.kernels``.
Column labels follow the LPS notebook convention: ``RV_5``, ``MedRV_5``,
``TSRV_5``, plus ``RK`` when kernels are available.

Returns ``dict[str, np.ndarray]`` keyed by column name (including ``date``
as UTC ``datetime64[ns]`` and ``n_bars``). Use :func:`panel_to_frame` for
notebooks.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from vf.bars import infer_grid_seconds, minutes_to_kn

__all__: list[str, ...] = (
    "daily_measure_panel",
    "panel_to_frame",
)

# ~14h of 5s bars (crypto 24/7); drop partial / thin UTC days.
_DEFAULT_MIN_COVERAGE = 14.0 / 24.0


def _import_estimators() -> dict[str, Any]:
    """Resolve measure / kernel callables by contract names."""
    from vf import kernels, measures

    needed = {
        "rv": getattr(measures, "rv", None),
        "rv_subsampled": getattr(measures, "rv_subsampled", None),
        "tsrv": getattr(measures, "tsrv", None),
        "medrv": getattr(measures, "medrv", None),
        "bpv": getattr(measures, "bpv", None),
        "trv": getattr(measures, "trv", None),
        "realized_kernel_parzen": getattr(kernels, "realized_kernel_parzen", None),
    }
    missing = [k for k, v in needed.items() if v is None and k in ("rv", "tsrv", "medrv")]
    if missing:
        raise ImportError(
            "daily_measure_panel requires vf.measures exports "
            f"{missing}; wait for Batch 1 A1 Measures-core"
        )
    return needed


def _coerce_logp_times(
    logp: np.ndarray | Any,
    times: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray]:
    """Boundary coerce: Series → arrays; else require ``times``."""
    if times is not None:
        y = np.asarray(logp, dtype=float).reshape(-1)
        t = np.asarray(times, dtype="datetime64[ns]").reshape(-1)
        if y.size != t.size:
            raise ValueError(f"logp/times length mismatch: {y.size} vs {t.size}")
        return y, t

    # pandas Series / Index at the boundary only
    if hasattr(logp, "to_numpy") and hasattr(logp, "index"):
        y = np.asarray(logp.to_numpy(), dtype=float).reshape(-1)
        idx = logp.index
        if hasattr(idx, "tz_convert"):
            if getattr(idx, "tz", None) is None:
                idx = idx.tz_localize("UTC")
            else:
                idx = idx.tz_convert("UTC")
            t = idx.tz_localize(None).to_numpy(dtype="datetime64[ns]")
        else:
            t = np.asarray(idx, dtype="datetime64[ns]").reshape(-1)
        if y.size != t.size:
            raise ValueError(f"logp/times length mismatch: {y.size} vs {t.size}")
        return y, t

    raise TypeError(
        "daily_measure_panel requires times=np.ndarray (datetime64) "
        "or a pandas Series with a DatetimeIndex"
    )


def _utc_day_keys(times: np.ndarray) -> np.ndarray:
    """Floor UTC timestamps to calendar day (``datetime64[D]``)."""
    t = np.asarray(times, dtype="datetime64[ns]")
    return t.astype("datetime64[D]")


def daily_measure_panel(
    logp: np.ndarray | Any,
    times: np.ndarray | None = None,
    freqs_min: tuple[int, ...] = (1, 5, 15),
    *,
    min_bars: int | None = None,
    grid_seconds: float | None = None,
    rk_H: int | None = None,
) -> dict[str, np.ndarray]:
    """Build day-level measure columns (numpy dict; ``date`` = UTC midnights).

    For each UTC day with enough bars, computes at every ``freqs_min`` entry:

    - ``RV_{k}``, ``RV_{k}_ss``, ``MedRV_{k}``, ``TSRV_{k}``, ``BPV_{k}``
    - ``TRV_{k}`` if ``vf.measures.trv`` exists
    - ``RK`` once per day if ``vf.kernels.realized_kernel_parzen`` exists

    Grid step ``kn`` is ``minutes_to_kn(k, grid_seconds)`` on the underlying
    UHF path (default: infer median spacing from ``times``, else 5s).

    Parameters
    ----------
    logp :
        Intraday log-prices (1-d ``np.ndarray``). A pandas Series with a
        DatetimeIndex is accepted at the boundary when ``times`` is omitted.
    times :
        UTC ``datetime64`` array aligned with ``logp``. Required unless
        ``logp`` is a DatetimeIndex Series.
    freqs_min :
        Calendar-minute sampling frequencies for the RV family.
    min_bars :
        Minimum observations per UTC day. Default ≈ 14h coverage at the
        inferred grid.
    grid_seconds :
        Override UHF bar length in seconds used for ``kn``.
    rk_H :
        Optional Parzen bandwidth passed through to
        ``realized_kernel_parzen`` (``None`` → kernel heuristic).

    Returns
    -------
    dict[str, np.ndarray]
        Column arrays of equal length. ``date`` is ``datetime64[ns]`` UTC
        midnights; measures are float64; ``n_bars`` is int64.
    """
    y_all, t_all = _coerce_logp_times(logp, times)
    est = _import_estimators()
    gs = float(grid_seconds) if grid_seconds is not None else infer_grid_seconds(t_all)
    if min_bars is None:
        bars_per_day = max(1, int(round(86400.0 / max(gs, 1e-9))))
        min_bars = max(1, int(round(_DEFAULT_MIN_COVERAGE * bars_per_day)))

    day_keys = _utc_day_keys(t_all)
    unique_days = np.unique(day_keys)

    rows: list[dict[str, Any]] = []
    for day in unique_days:
        mask = day_keys == day
        if int(np.count_nonzero(mask)) < min_bars:
            continue
        y = y_all[mask]
        row: dict[str, Any] = {
            "date": np.datetime64(day, "ns"),
            "n_bars": int(y.size),
        }
        for k in freqs_min:
            kn = minutes_to_kn(k, gs)
            row[f"RV_{k}"] = float(est["rv"](y, kn))
            if est["rv_subsampled"] is not None:
                row[f"RV_{k}_ss"] = float(est["rv_subsampled"](y, kn))
            row[f"MedRV_{k}"] = float(est["medrv"](y, kn))
            row[f"TSRV_{k}"] = float(est["tsrv"](y, kn))
            if est["bpv"] is not None:
                row[f"BPV_{k}"] = float(est["bpv"](y, kn))
            if est["trv"] is not None:
                row[f"TRV_{k}"] = float(est["trv"](y, kn))

        rk_fn = est["realized_kernel_parzen"]
        if rk_fn is not None:
            try:
                row["RK"] = float(rk_fn(y, H=rk_H))
            except TypeError:
                row["RK"] = float(rk_fn(y, rk_H) if rk_H is not None else rk_fn(y))

        rows.append(row)

    if not rows:
        raise RuntimeError(
            f"No complete days found (need ≥{min_bars} bars/day at ~{gs:g}s grid)."
        )

    keys = list(rows[0].keys())
    out: dict[str, np.ndarray] = {}
    for key in keys:
        vals = [r[key] for r in rows]
        if key == "date":
            out[key] = np.asarray(vals, dtype="datetime64[ns]")
        elif key == "n_bars":
            out[key] = np.asarray(vals, dtype=np.int64)
        else:
            out[key] = np.asarray(vals, dtype=float)
    return out


def panel_to_frame(panel: dict[str, np.ndarray]):
    """Notebook helper: panel dict → ``pd.DataFrame`` indexed by UTC ``date``."""
    import pandas as pd

    data = {k: v for k, v in panel.items() if k != "date"}
    idx = pd.DatetimeIndex(panel["date"], tz="UTC", name="date")
    return pd.DataFrame(data, index=idx).sort_index()
