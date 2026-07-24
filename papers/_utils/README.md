# `_utils` — Vision / parquet helpers

Import from notebooks after putting `papers/` on `sys.path` (via `NB_ROOT` walk-up).

```python
from _utils import (
    get_data_dir,
    load_or_download_agg_trades,
    load_or_download_book_depth,
    load_or_download_klines,
    signed_volume_bars,
    book_depth_imbalance,
)
```

Full URL / product notes: [`BINANCE_VISION_USDM.md`](../BINANCE_VISION_USDM.md).
