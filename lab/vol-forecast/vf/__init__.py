"""Vol-forecast lab package (`vf`).

Numpy-first public API. See ``API_CONTRACT.md`` for frozen signatures.

Core measure / eval imports are eager and pandas-free. Forecast helpers
(``har_design``, sklearn factories, …) load lazily so ``from vf import rv``
does not pull sklearn → pandas.
"""

from __future__ import annotations

from typing import Any

from vf.bars import (
    OhlcGrid,
    PriceGrid,
    infer_grid_seconds,
    load_uhf_last_price,
    log_prices,
    minutes_to_kn,
    ohlc_bars,
    ticks_to_last_price,
)
from vf.eval import expanding_oos, lead_proxy_loss, qlike
from vf.kernels import realized_kernel_parzen
from vf.measures import bpv, medrv, rv, rv_subsampled, trv, tsrv
from vf.panel import daily_measure_panel, panel_to_frame

__all__: list[str, ...] = (
    "OhlcGrid",
    "PriceGrid",
    "ar_design",
    "ar_lags",
    "ar_model_factory",
    "bpv",
    "daily_measure_panel",
    "expanding_oos",
    "fit_har",
    "fit_krr",
    "fit_ridge",
    "har_design",
    "har_lags",
    "har_model_factory",
    "infer_grid_seconds",
    "krr_model_factory",
    "lead_proxy_loss",
    "load_uhf_last_price",
    "log_prices",
    "medrv",
    "minutes_to_kn",
    "ohlc_bars",
    "panel_to_frame",
    "qlike",
    "realized_kernel_parzen",
    "ridge_model_factory",
    "rv",
    "rv_subsampled",
    "ticks_to_last_price",
    "trv",
    "tsrv",
)

_LAZY: dict[str, tuple[str, str]] = {
    "ar_lags": ("vf.features", "ar_lags"),
    "har_lags": ("vf.features", "har_lags"),
    "ar_design": ("vf.models", "ar_design"),
    "ar_model_factory": ("vf.models", "ar_model_factory"),
    "fit_har": ("vf.models", "fit_har"),
    "fit_krr": ("vf.models", "fit_krr"),
    "fit_ridge": ("vf.models", "fit_ridge"),
    "har_design": ("vf.models", "har_design"),
    "har_model_factory": ("vf.models", "har_model_factory"),
    "krr_model_factory": ("vf.models", "krr_model_factory"),
    "ridge_model_factory": ("vf.models", "ridge_model_factory"),
}


def __getattr__(name: str) -> Any:
    if name not in _LAZY:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    mod_name, attr = _LAZY[name]
    import importlib

    mod = importlib.import_module(mod_name)
    value = getattr(mod, attr)
    globals()[name] = value
    return value
