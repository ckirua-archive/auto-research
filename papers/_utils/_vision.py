"""Binance Vision USD-M downloaders + parquet caches under ``data/``.

Naming (flat ``DATA_DIR``, product in filename)::

    {SYMBOL}_{INTERVAL}_{YYYYMMDD}_{YYYYMMDD}.parquet   # klines
    {SYMBOL}_aggTrades_{YYYYMMDD}_{YYYYMMDD}.parquet
    {SYMBOL}_trades_{YYYYMMDD}_{YYYYMMDD}.parquet
    {SYMBOL}_bookDepth_{YYYYMMDD}_{YYYYMMDD}.parquet

UM Vision has **no ``1s`` klines** (spot does). Prefer ``aggTrades`` for sub-minute.
``bookDepth`` is daily-only ±1…5% mid cumulative depth (~30s), not full L2.
``bookTicker`` historical zips stopped ~2024-03/04 — not exposed as a loader here.
"""

from __future__ import annotations

import io
import time
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

from ._paths import get_data_dir

VISION = "https://data.binance.vision"

# Intervals present for UM futures on Vision (no 1s).
UM_KLINE_INTERVALS: tuple[str, ...] = (
    "1m",
    "3m",
    "5m",
    "15m",
    "30m",
    "1h",
    "2h",
    "4h",
    "6h",
    "8h",
    "12h",
    "1d",
)

_KLINE_COLS: list[str] = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "close_time",
    "quote_volume",
    "count",
    "taker_buy_volume",
    "taker_buy_quote_volume",
    "ignore",
]


def daterange(start: date, end: date):
    """Inclusive start, exclusive end (UTC calendar days)."""
    d = start
    while d < end:
        yield d
        d += timedelta(days=1)


def vision_get(path: str, *, sleep_s: float = 0.2, timeout: float = 120) -> bytes | None:
    """GET a Vision object. Returns None on 404. Throttles between calls."""
    url = f"{VISION}/{path.lstrip('/')}"
    r = requests.get(url, timeout=timeout)
    time.sleep(sleep_s)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.content


def read_vision_csv_zip(blob: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        name = zf.namelist()[0]
        with zf.open(name) as f:
            return pd.read_csv(f)


def _as_date(d: date | datetime | str) -> date:
    if isinstance(d, date) and not isinstance(d, datetime):
        return d
    if isinstance(d, datetime):
        return d.astimezone(timezone.utc).date() if d.tzinfo else d.date()
    return date.fromisoformat(str(d)[:10])


def _ymd(d: date) -> str:
    return f"{d:%Y%m%d}"


def _ensure_header(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Older Vision CSVs sometimes lack headers — detect and rename."""
    if list(df.columns) == cols:
        return df
    # First column looks numeric / id-like → no header
    first = str(df.columns[0])
    if first.lower() in {c.lower() for c in cols}:
        # Header present but maybe different casing / extras
        return df
    if len(df.columns) == len(cols):
        out = df.copy()
        out.columns = cols
        return out
    return df


# ---------------------------------------------------------------------------
# Daily downloaders
# ---------------------------------------------------------------------------


def download_um_daily_klines(
    symbol: str,
    interval: str,
    day: date,
    *,
    sleep_s: float = 0.2,
) -> pd.DataFrame | None:
    """Daily UM klines. ``interval='1s'`` is not available on Vision UM (404)."""
    if interval == "1s":
        raise ValueError("UM Vision has no 1s klines; use aggTrades/trades or 1m+")
    path = (
        f"data/futures/um/daily/klines/{symbol}/{interval}/"
        f"{symbol}-{interval}-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    df = _ensure_header(read_vision_csv_zip(blob), _KLINE_COLS)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    if "count" in df.columns and "n_trades" not in df.columns:
        df = df.rename(columns={"count": "n_trades"})
    return df.set_index("open_time").sort_index()


def download_um_daily_agg_trades(
    symbol: str,
    day: date,
    *,
    sleep_s: float = 0.2,
) -> pd.DataFrame | None:
    path = (
        f"data/futures/um/daily/aggTrades/{symbol}/"
        f"{symbol}-aggTrades-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    cols = [
        "agg_trade_id",
        "price",
        "quantity",
        "first_trade_id",
        "last_trade_id",
        "transact_time",
        "is_buyer_maker",
    ]
    df = _ensure_header(read_vision_csv_zip(blob), cols)
    df["transact_time"] = pd.to_datetime(df["transact_time"], unit="ms", utc=True)
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    if "is_buyer_maker" in df.columns:
        df["is_buyer_maker"] = df["is_buyer_maker"].astype(str).str.lower().isin(
            ["true", "1", "t"]
        )
    return df.dropna(subset=["price", "quantity"]).sort_values("transact_time")


def download_um_daily_trades(
    symbol: str,
    day: date,
    *,
    sleep_s: float = 0.2,
) -> pd.DataFrame | None:
    path = (
        f"data/futures/um/daily/trades/{symbol}/"
        f"{symbol}-trades-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    cols = ["id", "price", "qty", "quote_qty", "time", "is_buyer_maker"]
    df = _ensure_header(read_vision_csv_zip(blob), cols)
    df["time"] = pd.to_datetime(df["time"], unit="ms", utc=True)
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["qty"] = pd.to_numeric(df["qty"], errors="coerce")
    if "is_buyer_maker" in df.columns:
        df["is_buyer_maker"] = df["is_buyer_maker"].astype(str).str.lower().isin(
            ["true", "1", "t"]
        )
    return df.dropna(subset=["price", "qty"]).sort_values("time")


def download_um_daily_book_depth(
    symbol: str,
    day: date,
    *,
    sleep_s: float = 0.2,
) -> pd.DataFrame | None:
    """±% mid cumulative depth snapshots (~30s). Not full L2."""
    path = (
        f"data/futures/um/daily/bookDepth/{symbol}/"
        f"{symbol}-bookDepth-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    cols = ["timestamp", "percentage", "depth", "notional"]
    df = _ensure_header(read_vision_csv_zip(blob), cols)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["percentage"] = pd.to_numeric(df["percentage"], errors="coerce")
    df["depth"] = pd.to_numeric(df["depth"], errors="coerce")
    df["notional"] = pd.to_numeric(df["notional"], errors="coerce")
    return df.dropna(subset=["timestamp", "percentage"]).sort_values(
        ["timestamp", "percentage"]
    )


# ---------------------------------------------------------------------------
# Range loaders → parquet cache
# ---------------------------------------------------------------------------


def _concat_days(parts: list[pd.DataFrame]) -> pd.DataFrame:
    """Concat indexed day frames; preserve DatetimeIndex."""
    if not parts:
        raise RuntimeError("No Vision files downloaded for requested range")
    out = pd.concat(parts, axis=0)
    if isinstance(out.index, pd.DatetimeIndex):
        out = out[~out.index.duplicated(keep="last")].sort_index()
    return out


def load_or_download_klines(
    symbol: str,
    interval: str,
    start: date | datetime | str,
    end: date | datetime | str,
    *,
    data_dir: Path | None = None,
    sleep_s: float = 0.2,
    force: bool = False,
) -> pd.DataFrame:
    """Load/cache UM daily klines for ``[start, end)`` under DATA_DIR."""
    start_d, end_d = _as_date(start), _as_date(end)
    data_dir = data_dir or get_data_dir()
    cache = data_dir / f"{symbol}_{interval}_{_ymd(start_d)}_{_ymd(end_d)}.parquet"
    if cache.exists() and not force:
        df = pd.read_parquet(cache)
        if not isinstance(df.index, pd.DatetimeIndex):
            if "open_time" in df.columns:
                df = df.set_index(pd.to_datetime(df["open_time"], utc=True))
            else:
                df.index = pd.to_datetime(df.index, utc=True)
        return df.sort_index()

    parts: list[pd.DataFrame] = []
    for day in daterange(start_d, end_d):
        part = download_um_daily_klines(symbol, interval, day, sleep_s=sleep_s)
        if part is not None:
            parts.append(part)
    bars = _concat_days(parts)
    bars.to_parquet(cache)
    return bars


def load_or_download_agg_trades(
    symbol: str,
    start: date | datetime | str,
    end: date | datetime | str,
    *,
    data_dir: Path | None = None,
    sleep_s: float = 0.2,
    force: bool = False,
) -> pd.DataFrame:
    """Load/cache UM daily aggTrades for ``[start, end)``."""
    start_d, end_d = _as_date(start), _as_date(end)
    data_dir = data_dir or get_data_dir()
    cache = data_dir / f"{symbol}_aggTrades_{_ymd(start_d)}_{_ymd(end_d)}.parquet"
    if cache.exists() and not force:
        return pd.read_parquet(cache)

    parts: list[pd.DataFrame] = []
    for day in daterange(start_d, end_d):
        part = download_um_daily_agg_trades(symbol, day, sleep_s=sleep_s)
        if part is not None:
            parts.append(part)
    if not parts:
        raise RuntimeError(f"No aggTrades for {symbol} in [{start_d}, {end_d})")
    df = pd.concat(parts, ignore_index=True).sort_values("transact_time")
    df.to_parquet(cache, index=False)
    return df


def load_or_download_trades(
    symbol: str,
    start: date | datetime | str,
    end: date | datetime | str,
    *,
    data_dir: Path | None = None,
    sleep_s: float = 0.2,
    force: bool = False,
) -> pd.DataFrame:
    """Load/cache UM daily trades (every fill; larger than aggTrades)."""
    start_d, end_d = _as_date(start), _as_date(end)
    data_dir = data_dir or get_data_dir()
    cache = data_dir / f"{symbol}_trades_{_ymd(start_d)}_{_ymd(end_d)}.parquet"
    if cache.exists() and not force:
        return pd.read_parquet(cache)

    parts: list[pd.DataFrame] = []
    for day in daterange(start_d, end_d):
        part = download_um_daily_trades(symbol, day, sleep_s=sleep_s)
        if part is not None:
            parts.append(part)
    if not parts:
        raise RuntimeError(f"No trades for {symbol} in [{start_d}, {end_d})")
    df = pd.concat(parts, ignore_index=True).sort_values("time")
    df.to_parquet(cache, index=False)
    return df


def load_or_download_book_depth(
    symbol: str,
    start: date | datetime | str,
    end: date | datetime | str,
    *,
    data_dir: Path | None = None,
    sleep_s: float = 0.2,
    force: bool = False,
) -> pd.DataFrame:
    """Load/cache UM daily bookDepth for ``[start, end)``."""
    start_d, end_d = _as_date(start), _as_date(end)
    data_dir = data_dir or get_data_dir()
    cache = data_dir / f"{symbol}_bookDepth_{_ymd(start_d)}_{_ymd(end_d)}.parquet"
    if cache.exists() and not force:
        return pd.read_parquet(cache)

    parts: list[pd.DataFrame] = []
    for day in daterange(start_d, end_d):
        part = download_um_daily_book_depth(symbol, day, sleep_s=sleep_s)
        if part is not None:
            parts.append(part)
    if not parts:
        raise RuntimeError(f"No bookDepth for {symbol} in [{start_d}, {end_d})")
    df = pd.concat(parts, ignore_index=True).sort_values(["timestamp", "percentage"])
    df.to_parquet(cache, index=False)
    return df
