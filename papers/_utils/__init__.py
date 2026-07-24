"""Shared Binance Vision / cache helpers for auto-research notebooks.

Typical notebook preamble::

    import sys
    from pathlib import Path

    NB_ROOT = Path.cwd().resolve()
    for _ in range(6):
        if (NB_ROOT / "data").exists() and (NB_ROOT / "papers").exists():
            break
        if NB_ROOT.parent == NB_ROOT:
            break
        NB_ROOT = NB_ROOT.parent
    sys.path.insert(0, str(NB_ROOT / "papers"))

    from _utils import (
        find_nb_root,
        get_data_dir,
        load_or_download_agg_trades,
        load_or_download_book_depth,
        load_or_download_klines,
        trade_signs,
        book_depth_imbalance,
    )

See ``BINANCE_VISION_USDM.md`` for URL layouts and caveats (no UM ``1s`` klines;
``bookDepth`` is ±% mid bands ~30s, not full L2; ``bookTicker`` archive ended ~2024-03).
"""

from __future__ import annotations

from ._features import book_depth_imbalance, signed_volume_bars, trade_signs
from ._paths import find_nb_root, get_data_dir
from ._vision import (
    UM_KLINE_INTERVALS,
    daterange,
    download_um_daily_agg_trades,
    download_um_daily_book_depth,
    download_um_daily_klines,
    download_um_daily_trades,
    load_or_download_agg_trades,
    load_or_download_book_depth,
    load_or_download_klines,
    load_or_download_trades,
    read_vision_csv_zip,
    vision_get,
)

__all__: list[str, ...] = (
    "UM_KLINE_INTERVALS",
    "book_depth_imbalance",
    "daterange",
    "download_um_daily_agg_trades",
    "download_um_daily_book_depth",
    "download_um_daily_klines",
    "download_um_daily_trades",
    "find_nb_root",
    "get_data_dir",
    "load_or_download_agg_trades",
    "load_or_download_book_depth",
    "load_or_download_klines",
    "load_or_download_trades",
    "read_vision_csv_zip",
    "signed_volume_bars",
    "trade_signs",
    "vision_get",
)
