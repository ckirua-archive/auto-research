# Binance Vision — USDM futures data (agent guide)

Practical notes for agents working in `/home/dev/auto-research` when you need **historical** ticks, klines, or order-book-related dumps for **USD‑M perpetual/futures** (`BTCUSDT`, etc.).

**Why this file lives under `papers/`:** that is the notebook working area (`vol-forecast`, `vol-surface`, `rough-volatility`). Repo-root caches stay in `../data/` via `NB_ROOT` (see below).

Official docs: [data.binance.vision](https://data.binance.vision/) · [binance/binance-public-data](https://github.com/binance/binance-public-data)

---

## Vision vs live REST (FAPI)

| | **Binance Vision** | **FAPI** (`https://fapi.binance.com`) |
|---|---|---|
| Use for | Bulk historical archives (days/months of ticks, klines, depth snapshots) | Live / recent windows, exchangeInfo, funding now, pagination |
| Auth | **None** (public HTTP GET of zip files) | Public market endpoints need no key; weight limits apply |
| Shape | One zip per symbol × day (or month) | JSON pages (`limit` ≤ 1500 for klines) |
| Latency | Next-day for daily; monthly on first Monday of month | Real-time |

**Prefer Vision** when you need multi-day `aggTrades`/`trades`, long kline history without hammering `/fapi/v1/klines`, or `bookDepth` archives.

**Prefer FAPI** (as existing notebooks do) for topping up the last ~hours/days into parquet caches, or anything Vision has not published yet (today’s incomplete day).

Notebooks already note: **USDM has no 1s klines on FAPI**. Vision UM also has **no `1s` kline archives** (spot `1s` exists; UM does not). Build sub-minute series from `aggTrades`/`trades` if needed.

---

## Base URL and path conventions

```
https://data.binance.vision/data/futures/um/{daily|monthly}/{product}/...
```

- **Market:** `futures/um` = USD‑M. (COIN‑M is `futures/cm` — out of scope here.)
- **Symbol:** uppercase futures symbol, e.g. `BTCUSDT` (same as FAPI `symbol`).
- **Dates (UTC):** daily `YYYY-MM-DD`; monthly `YYYY-MM`.
- **Checksum:** sibling `*.zip.CHECKSUM` (sha256) next to each zip.

List prefixes via S3 API (HTML browser UI is awkward for agents):

```text
https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?list-type=2&prefix=data/futures/um/daily/&delimiter=/
```

### Products that exist under `futures/um` (verified)

| Product | Daily | Monthly | Notes |
|---|---|---|---|
| `aggTrades` | yes | yes | Preferred tick aggregate |
| `trades` | yes | yes | Every fill; larger than aggTrades |
| `klines` | yes | yes | Interval subfolder; see intervals below |
| `markPriceKlines` | yes | yes | Same layout as klines |
| `indexPriceKlines` | yes | yes | Same layout as klines |
| `premiumIndexKlines` | yes | yes | Same layout as klines |
| `bookDepth` | **yes only** | no | ±% mid depth snapshots (~30s), **not** full L2 |
| `metrics` | **yes only** | no | OI / L-S ratios (~5m) |
| `fundingRate` | no | **yes only** | |
| `bookTicker` | historical | historical | **Stopped ~2024-03/04** — see caveats |

**Not available as continuous L2 history:** Vision does **not** ship full order-book event streams / tick-level depth continuum for UM. Binance stated tick-level historical order book support ended (Nov 2024). What you *do* get for “order book” work:

1. **`bookDepth`** (ongoing): cumulative depth at mid ±1…5%, ~30s samples.
2. **`bookTicker`** (archive ended ~2024-03-30 daily / 2024-04 monthly): best bid/ask updates only — use only for that historical window.

---

## Exact URL / filename patterns

### Ticks — `aggTrades` (usually enough)

```text
.../daily/aggTrades/{SYMBOL}/{SYMBOL}-aggTrades-{YYYY-MM-DD}.zip
.../monthly/aggTrades/{SYMBOL}/{SYMBOL}-aggTrades-{YYYY-MM}.zip
```

Example:

```text
https://data.binance.vision/data/futures/um/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2026-07-21.zip
```

Zip contains one CSV, e.g. `BTCUSDT-aggTrades-2026-07-21.csv`.

**Columns (header present in recent files):**

`agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker`

`transact_time` = ms UTC.

### Ticks — `trades`

```text
.../daily/trades/{SYMBOL}/{SYMBOL}-trades-{YYYY-MM-DD}.zip
.../monthly/trades/{SYMBOL}/{SYMBOL}-trades-{YYYY-MM}.zip
```

**Columns:** `id,price,qty,quote_qty,time,is_buyer_maker`

### Klines

```text
.../daily/klines/{SYMBOL}/{INTERVAL}/{SYMBOL}-{INTERVAL}-{YYYY-MM-DD}.zip
.../monthly/klines/{SYMBOL}/{INTERVAL}/{SYMBOL}-{INTERVAL}-{YYYY-MM}.zip
```

Example (1m):

```text
https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1m/BTCUSDT-1m-2026-07-21.zip
```

**Intervals present for UM:** `1m,3m,5m,15m,30m,1h,2h,4h,6h,8h,12h,1d` (and monthly archives also list `3d,1w,1mo`). **`1s` → 404 for UM.**

**Columns:**  
`open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore`  
(`open_time` / `close_time` ms UTC). Align names with notebook FAPI caches (`n_trades` ↔ `count`, etc.) when merging.

### Order book related — `bookDepth` (use this for depth)

```text
.../daily/bookDepth/{SYMBOL}/{SYMBOL}-bookDepth-{YYYY-MM-DD}.zip
```

**Columns:** `timestamp,percentage,depth,notional`

- `timestamp`: wall clock UTC string (`YYYY-MM-DD HH:MM:SS`)
- `percentage`: `-5…-1` and `+1…+5` (% from mid)
- `depth`: cumulative size in **coin**
- `notional`: cumulative size in **USDT**

~**30s** between snapshot groups. This is **not** price-level L2 and **not** every book update.

### Best bid/ask history — `bookTicker` (limited window)

```text
.../daily/bookTicker/{SYMBOL}/{SYMBOL}-bookTicker-{YYYY-MM-DD}.zip
.../monthly/bookTicker/{SYMBOL}/{SYMBOL}-bookTicker-{YYYY-MM}.zip
```

**Columns:** `update_id,best_bid_price,best_bid_qty,best_ask_price,best_ask_qty,transaction_time,event_time`

For major symbols, daily files run roughly **2023-05-16 → 2024-03-30** only. Do not expect recent `bookTicker` zips.

### Also useful (same Vision tree)

```text
.../monthly/fundingRate/{SYMBOL}/{SYMBOL}-fundingRate-{YYYY-MM}.zip
.../daily/metrics/{SYMBOL}/{SYMBOL}-metrics-{YYYY-MM-DD}.zip
.../daily/markPriceKlines/{SYMBOL}/{INTERVAL}/...
```

---

## Repo cache layout (`DATA_DIR`)

Existing notebooks resolve repo root and cache under flat `data/`:

```python
from pathlib import Path

NB_ROOT = Path.cwd().resolve()
for _ in range(6):
    if (NB_ROOT / "data").exists() and (NB_ROOT / "papers").exists():
        break
    if NB_ROOT.parent == NB_ROOT:
        break
    NB_ROOT = NB_ROOT.parent
DATA_DIR = NB_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
```

**Already on disk (FAPI / EAPI style):**

```text
data/BTCUSDT_1m_YYYYMMDD_YYYYMMDD.parquet
data/BTCUSDT_funding_YYYYMMDD_YYYYMMDD.parquet
data/BTCUSDT_eapi_*.parquet
```

**Recommended Vision-derived parquet (same flat dir, product in name):**

```text
data/{SYMBOL}_{INTERVAL}_{YYYYMMDD}_{YYYYMMDD}.parquet          # klines — reuse existing pattern
data/{SYMBOL}_aggTrades_{YYYYMMDD}_{YYYYMMDD}.parquet
data/{SYMBOL}_trades_{YYYYMMDD}_{YYYYMMDD}.parquet
data/{SYMBOL}_bookDepth_{YYYYMMDD}_{YYYYMMDD}.parquet
```

**Optional raw zip mirror** (avoid re-downloading large ticks):

```text
data/vision/um/daily/aggTrades/BTCUSDT/...
data/vision/um/daily/bookDepth/BTCUSDT/...
```

Prefer **monthly** Vision zips for long ranges; use **daily** for partial months / recent days. Skip today (often missing until next day UTC).

---

## Minimal download → parquet snippets

Deps: `requests`, `pandas`, `pyarrow` (see repo `requirements.txt`). No API key.

```python
from __future__ import annotations

import io
import time
import zipfile
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

VISION = "https://data.binance.vision"
# DATA_DIR from NB_ROOT walk (see above)


def vision_get(path: str, *, sleep_s: float = 0.2) -> bytes | None:
    """GET a Vision object. Returns None on 404. Be polite between calls."""
    url = f"{VISION}/{path.lstrip('/')}"
    r = requests.get(url, timeout=120)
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


def download_um_daily_klines(
    symbol: str, interval: str, day: date, *, sleep_s: float = 0.2
) -> pd.DataFrame | None:
    path = (
        f"data/futures/um/daily/klines/{symbol}/{interval}/"
        f"{symbol}-{interval}-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    df = read_vision_csv_zip(blob)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    return df.set_index("open_time").sort_index()


def download_um_daily_agg_trades(
    symbol: str, day: date, *, sleep_s: float = 0.2
) -> pd.DataFrame | None:
    path = (
        f"data/futures/um/daily/aggTrades/{symbol}/"
        f"{symbol}-aggTrades-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    df = read_vision_csv_zip(blob)
    df["transact_time"] = pd.to_datetime(df["transact_time"], unit="ms", utc=True)
    return df


def download_um_daily_book_depth(
    symbol: str, day: date, *, sleep_s: float = 0.2
) -> pd.DataFrame | None:
    path = (
        f"data/futures/um/daily/bookDepth/{symbol}/"
        f"{symbol}-bookDepth-{day:%Y-%m-%d}.zip"
    )
    blob = vision_get(path, sleep_s=sleep_s)
    if blob is None:
        return None
    df = read_vision_csv_zip(blob)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def daterange(start: date, end: date):
    """Inclusive start, exclusive end."""
    d = start
    while d < end:
        yield d
        d += timedelta(days=1)


# Example: 3 days of 1m klines → parquet (merge with FAPI cache naming)
symbol, interval = "BTCUSDT", "1m"
start, end = date(2026, 7, 19), date(2026, 7, 22)
parts = []
for day in daterange(start, end):
    part = download_um_daily_klines(symbol, interval, day)
    if part is not None:
        parts.append(part)

bars = pd.concat(parts).sort_index()
bars = bars[~bars.index.duplicated(keep="last")]
out = DATA_DIR / f"{symbol}_{interval}_{start:%Y%m%d}_{end:%Y%m%d}.parquet"
bars.to_parquet(out)
print("wrote", out, "rows", len(bars))
```

Monthly klines (fewer requests):

```python
ym = "2026-06"
path = f"data/futures/um/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{ym}.zip"
blob = vision_get(path)
df = read_vision_csv_zip(blob)
```

HEAD before GET if you only need existence:

```python
r = requests.head(f"{VISION}/{path}", timeout=30, allow_redirects=True)
# 200 = present, 404 = missing for that day/product
```

---

## Rate limits / politeness

- No API key; still **throttle** (e.g. 150–300 ms between GETs; back off on 429/5xx).
- Prefer **monthly** archives for multi-month backfills.
- Cache zips or parquet under `DATA_DIR`; do not re-download unchanged days.
- Optional integrity: download `*.zip.CHECKSUM` and `sha256sum -c`.

---

## Caveats (read before inventing products)

1. **No UM `1s` klines** on Vision or FAPI — use ticks or 1m+ (notebooks already assume 1m grids for RV/roughness).
2. **`bookDepth` ≠ full L2** — percentage-band cumulative snapshots ~30s; not continuum, not price levels.
3. **`bookTicker` archive ended ~Mar/Apr 2024** — recent BBO history is not on Vision; use live WS/`bookTicker` REST only for current data.
4. **UTC calendar days** in filenames; crypto trades 24/7 — no session gaps, but DST is irrelevant.
5. **Availability gaps / 404s** — listing/delisting, partial early history, and “today” missing until next day; always handle 404.
6. **Headers** — recent CSVs include headers; very old files sometimes did not (check first line if parse fails).
7. **FAPI vs Vision merge** — Vision good for bulk; notebooks’ `fetch_usdm_klines` still useful to top up after last Vision day into the same `{SYMBOL}_{INTERVAL}_*.parquet` pattern.
8. **Do not confuse** spot (`data/spot/...`) or COIN‑M (`futures/cm/...`) paths with UM.

---

## Quick decision tree

```
Need last few hours / top-up cache?     → FAPI /fapi/v1/klines (notebook pattern)
Need months of 1m+ bars?                → Vision monthly/daily klines → parquet
Need tick / sub-minute series?          → Vision aggTrades (or trades)
Need historical depth / liquidity?      → Vision daily bookDepth (bands, ~30s)
Need historical best bid/ask stream?    → Vision bookTicker only if date ≤ ~2024-03
Need full L2 event history?             → Not on Vision — say so; do not invent URLs
```

---

## References in this repo

- `NB_ROOT` / `DATA_DIR` / `FAPI` + `fetch_usdm_klines`: e.g. `papers/rough-volatility/Volatility_is_rough.ipynb`, `papers/vol-forecast/*.ipynb`
- Shared cache directory: `/home/dev/auto-research/data/`
- This guide: `papers/BINANCE_VISION_USDM.md`
