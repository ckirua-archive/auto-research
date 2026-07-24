"""Tick / trade resampling → UHF price grids and log-prices.

Vision loaders return pandas DataFrames at the **boundary**; this module
resamples with pandas then converts ASAP to ``np.ndarray`` +
``np.datetime64`` time arrays. Public returns are numpy-first.

Prefer ``load_or_download_trades`` then fall back to
``load_or_download_agg_trades`` (same 5s last-price grid). Callers should
record the returned ``source`` string when documenting empirics.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np

__all__: list[str, ...] = (
    "OhlcGrid",
    "PriceGrid",
    "infer_grid_seconds",
    "load_uhf_last_price",
    "log_prices",
    "minutes_to_kn",
    "ohlc_bars",
    "ohlc_grid_to_frame",
    "price_grid_to_series",
    "ticks_to_last_price",
)

_REPO_ROOT = Path(__file__).resolve().parents[3]
_PAPERS = _REPO_ROOT / "papers"

_TIME_CANDIDATES: tuple[str, ...] = ("time", "transact_time", "timestamp", "datetime")
_PRICE_CANDIDATES: tuple[str, ...] = ("price", "close", "px")


def _vision_loaders():
    """Lazy import Vision trade loaders (pulls pandas via papers._utils)."""
    if _PAPERS.is_dir() and str(_PAPERS) not in sys.path:
        sys.path.insert(0, str(_PAPERS))
    from _utils import load_or_download_agg_trades, load_or_download_trades

    return load_or_download_trades, load_or_download_agg_trades


@dataclass(frozen=True, slots=True)
class PriceGrid:
    """UHF last-price path: float prices + UTC ``datetime64[ns]`` times."""

    price: np.ndarray
    times: np.ndarray


@dataclass(frozen=True, slots=True)
class OhlcGrid:
    """OHLC bars: float columns + UTC ``datetime64[ns]`` times."""

    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    times: np.ndarray


def _import_pandas():
    import pandas as pd

    return pd


def _ensure_utc_index(idx: Any) -> Any:
    pd = _import_pandas()
    idx = pd.DatetimeIndex(idx)
    if idx.tz is None:
        return idx.tz_localize("UTC")
    return idx.tz_convert("UTC")


def _to_utc_datetime64(index: Any) -> np.ndarray:
    """UTC DatetimeIndex → naive UTC ``datetime64[ns]`` (numpy-friendly)."""
    pd = _import_pandas()
    idx = _ensure_utc_index(index)
    # Drop tz for numpy; values are UTC wall times.
    return idx.tz_convert("UTC").tz_localize(None).to_numpy(dtype="datetime64[ns]")


def _pick_column(df: Any, candidates: tuple[str, ...], *, kind: str) -> str:
    lower = {c.lower(): c for c in df.columns}
    for name in candidates:
        if name in df.columns:
            return name
        if name.lower() in lower:
            return lower[name.lower()]
    raise KeyError(
        f"Could not find {kind} column among {candidates}; got {list(df.columns)}"
    )


def _tick_price_series(df: Any) -> Any:
    """Extract a UTC-indexed price Series from trades or aggTrades rows (boundary)."""
    pd = _import_pandas()
    if isinstance(df.index, pd.DatetimeIndex) and (
        "price" in df.columns or "close" in df.columns
    ):
        price_col = "price" if "price" in df.columns else "close"
        s = pd.to_numeric(df[price_col], errors="coerce")
        s.index = _ensure_utc_index(pd.DatetimeIndex(df.index))
        return s.sort_index().dropna()

    time_col = _pick_column(df, _TIME_CANDIDATES, kind="time")
    price_col = _pick_column(df, _PRICE_CANDIDATES, kind="price")
    ts = pd.to_datetime(df[time_col], utc=True)
    px = pd.to_numeric(df[price_col], errors="coerce")
    s = pd.Series(px.to_numpy(dtype=float), index=pd.DatetimeIndex(ts), name="price")
    return s.sort_index().dropna()


def ticks_to_last_price(df: Any, freq: str = "5s") -> PriceGrid:
    """Resample tick/trade DataFrame to last price on a UTC grid.

    Accepts Vision ``trades`` / ``aggTrades`` frames (or a DatetimeIndex frame
    with ``price``/``close``). Empty bins are dropped. Returns a
    :class:`PriceGrid` of float prices and UTC ``datetime64[ns]`` times.
    """
    tick_px = _tick_price_series(df)
    out = tick_px.resample(freq).last().dropna()
    price = np.asarray(out.to_numpy(), dtype=float)
    times = _to_utc_datetime64(out.index)
    return PriceGrid(price=price, times=times)


def ohlc_bars(df: Any, freq: str = "1min") -> OhlcGrid:
    """Resample tick/trade DataFrame to OHLC on a UTC grid."""
    tick_px = _tick_price_series(df)
    g = tick_px.resample(freq)
    pd = _import_pandas()
    bars = pd.DataFrame(
        {
            "open": g.first(),
            "high": g.max(),
            "low": g.min(),
            "close": g.last(),
        }
    ).dropna(subset=["close"])
    times = _to_utc_datetime64(bars.index)
    return OhlcGrid(
        open=np.asarray(bars["open"].to_numpy(), dtype=float),
        high=np.asarray(bars["high"].to_numpy(), dtype=float),
        low=np.asarray(bars["low"].to_numpy(), dtype=float),
        close=np.asarray(bars["close"].to_numpy(), dtype=float),
        times=times,
    )


def log_prices(price: np.ndarray | PriceGrid) -> np.ndarray:
    """Natural log of strictly positive prices. Not scaled by 100."""
    if isinstance(price, PriceGrid):
        px = np.asarray(price.price, dtype=float)
    else:
        px = np.asarray(price, dtype=float).reshape(-1)
    if np.any(~np.isfinite(px)) or np.any(px <= 0):
        raise ValueError("log_prices requires finite, strictly positive prices")
    return np.log(px)


def infer_grid_seconds(times: np.ndarray) -> float:
    """Median positive bar spacing in seconds (default 5 if unresolvable)."""
    t = np.asarray(times, dtype="datetime64[ns]").reshape(-1)
    if t.size < 2:
        return 5.0
    deltas = np.diff(t).astype("timedelta64[ns]").astype(np.int64) / 1e9
    deltas = deltas[deltas > 0]
    if deltas.size == 0:
        return 5.0
    return float(np.median(deltas))


def minutes_to_kn(minutes: float | int, grid_seconds: float = 5.0) -> int:
    """Calendar minutes → observation step on a ``grid_seconds`` UHF path."""
    gs = max(float(grid_seconds), 1e-9)
    return max(1, int(round(float(minutes) * 60.0 / gs)))


def load_uhf_last_price(
    symbol: str,
    start: date | datetime | str,
    end: date | datetime | str,
    *,
    freq: str = "5s",
    data_dir: Path | None = None,
    sleep_s: float = 0.2,
    force: bool = False,
) -> tuple[PriceGrid, str]:
    """Load Vision ticks → last-price grid; prefer trades, else aggTrades.

    Returns
    -------
    grid :
        :class:`PriceGrid` on ``freq`` (UTC times).
    source :
        ``\"trades\"`` or ``\"aggTrades\"`` — document this in memos / races.
    """
    load_trades, load_agg = _vision_loaders()
    kwargs: dict[str, Any] = {
        "data_dir": data_dir,
        "sleep_s": sleep_s,
        "force": force,
    }
    try:
        raw = load_trades(symbol, start, end, **kwargs)
        source = "trades"
    except Exception:  # noqa: BLE001 — cache miss / empty window → fallback
        raw = load_agg(symbol, start, end, **kwargs)
        source = "aggTrades"
    return ticks_to_last_price(raw, freq=freq), source


def price_grid_to_series(grid: PriceGrid, name: str = "price"):
    """Notebook helper: :class:`PriceGrid` → UTC-indexed ``pd.Series``."""
    pd = _import_pandas()
    idx = pd.DatetimeIndex(grid.times, tz="UTC")
    return pd.Series(np.asarray(grid.price, dtype=float), index=idx, name=name)


def ohlc_grid_to_frame(grid: OhlcGrid):
    """Notebook helper: :class:`OhlcGrid` → UTC-indexed ``pd.DataFrame``."""
    pd = _import_pandas()
    idx = pd.DatetimeIndex(grid.times, tz="UTC")
    return pd.DataFrame(
        {
            "open": np.asarray(grid.open, dtype=float),
            "high": np.asarray(grid.high, dtype=float),
            "low": np.asarray(grid.low, dtype=float),
            "close": np.asarray(grid.close, dtype=float),
        },
        index=idx,
    )
