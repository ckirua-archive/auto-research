# `vf` public API contract (Phase 1)

Frozen signatures for Batch 1+ extract agents. **Contract wins** over notebook naming when they disagree.

## Conventions

| Rule | Detail |
|---|---|
| Package | `lab/vol-forecast/vf/` — plain package; no pyproject yet |
| Import path | `PYTHONPATH=lab/vol-forecast` → `from vf import ...` |
| **Numpy-first** | Core math is **numpy only**. Pandas only at Vision/DataFrame boundaries and in thin optional `*_to_frame` / `*_to_series` notebook helpers (import pandas **inside** the helper) |
| `__all__` | Always a `tuple` of `str`, annotated `list[str, ...]` |
| Return type of measures | **Float QV (variance)**, not annualized vol, unless the name starts with `vol_` |
| Annualization (display only) | \(\sqrt{365\cdot}\) for 24/7 crypto when reporting vol |
| Data I/O | **Import** from `papers._utils`; do not reimplement Vision downloads |
| UHF grid | Prefer Vision **`trades`** → 5s last price; if trades cache missing for the window, fall back to **`aggTrades`** (same 5s resample). Callers must document which source was used |
| Phase 1 target | Next UTC-day QV **proxy** = lead robust consensus of `{RV_5m, MedRV_5m, TSRV}` (Patton-style), not latent QV |
| Out of scope Phase 1 | MCS / Romano–Wolf; jump-share features; PDV / ML Reg II / wavelet |

Canonical notebook sources and Batch ownership live in the lab plan; extract from notebooks — do not invent estimators. Cite paper equation refs in docstrings.

---

## Data path (not in `vf`; documented for agents)

```python
# Prefer trades (every fill); fall back to aggTrades
from _utils import load_or_download_trades, load_or_download_agg_trades

trades = load_or_download_trades(symbol, start, end, data_dir=...)
# if unavailable → load_or_download_agg_trades(...)
# then: vf.bars.ticks_to_last_price(...) → PriceGrid (numpy)
```

---

## `vf.bars`

Boundary loaders accept Vision **DataFrames**; public returns are numpy grids.

```python
@dataclass(frozen=True)
class PriceGrid:
    price: np.ndarray          # float64
    times: np.ndarray          # datetime64[ns], UTC (tz-naive UTC wall)

@dataclass(frozen=True)
class OhlcGrid:
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    times: np.ndarray          # datetime64[ns], UTC

def ticks_to_last_price(df: pd.DataFrame, freq: str = "5s") -> PriceGrid:
    """Resample tick/trade rows to last price; convert ASAP to PriceGrid."""

def log_prices(price: np.ndarray | PriceGrid) -> np.ndarray:
    """Natural log of price array (unscaled ln P)."""

def ohlc_bars(df: pd.DataFrame, freq: str = "1min") -> OhlcGrid: ...

def infer_grid_seconds(times: np.ndarray) -> float: ...
def minutes_to_kn(minutes: float | int, grid_seconds: float = 5.0) -> int: ...

def load_uhf_last_price(...) -> tuple[PriceGrid, str]: ...

# Optional notebook helpers (pandas imported inside):
def price_grid_to_series(grid: PriceGrid, name: str = "price") -> pd.Series: ...
def ohlc_grid_to_frame(grid: OhlcGrid) -> pd.DataFrame: ...
```

---

## `vf.measures`

**No pandas imports.** Intraday input `y` is a **1-d log-price `np.ndarray`** for one UTC day (array-like / `.to_numpy()` coerced at entry).
`kn` is the grid step in observations (e.g. on 5s grid, `kn=60` ≈ 5 minutes).

```python
def rv(y: np.ndarray, kn: int) -> float:
    """Realized variance on grid kn."""

def rv_subsampled(y: np.ndarray, kn: int) -> float:
    """Subsample-averaged RV at lag kn."""

def tsrv(y: np.ndarray, kn: int) -> float:
    """Two-scale realized variance (noise-debiased)."""

def medrv(y: np.ndarray, kn: int) -> float:
    """Median realized variance (jump-robust)."""

def bpv(y: np.ndarray, kn: int) -> float:
    """Bipower variation (jump-robust)."""

def trv(y: np.ndarray, kn: int) -> float:
    """Truncated realized variance."""
```

Unified names (do **not** export notebook aliases like `rv_grid` / `tsrv_day` as public API).

OHLC hist-vol estimators may live here or behind thin wrappers once `kernels` / bars OHLC exist — still return **variance** unless `vol_`-prefixed.

---

## `vf.kernels`

**No pandas imports.** Owned separately in Batch 1 to avoid merge conflicts; `measures` may re-export later.

```python
def realized_kernel_parzen(y: np.ndarray, H: int | None = None) -> float:
    """Parzen realized kernel QV. If H is None, use documented bandwidth heuristic;
    callers should pass H explicitly for reproducible races."""
```

Bandwidth heuristic must be documented in the docstring (`H ∝ n^{3/5}` style). Override `H` required for reproducibility in memos.

---

## `vf.panel`

```python
def daily_measure_panel(
    logp: np.ndarray,
    times: np.ndarray | None = None,
    freqs_min: tuple[int, ...] = (1, 5, 15),
) -> dict[str, np.ndarray]:
    """Build day-level measure columns.
    Returns dict of equal-length arrays: ``date`` (datetime64[ns] UTC midnights),
    ``n_bars`` (int64), and float measure columns (RV_k, MedRV_k, TSRV_k, …, RK).
    ``times`` required unless ``logp`` is a DatetimeIndex Series at the boundary.
    """

def panel_to_frame(panel: dict[str, np.ndarray]) -> pd.DataFrame:
    """Optional notebook helper; imports pandas inside."""
```

---

## `vf.eval`

**No pandas imports in core math.**

```python
def qlike(forecast: np.ndarray | float, realized: np.ndarray | float) -> float:
    """Mean QLIKE loss over aligned finite positive pairs."""

def lead_proxy_loss(
    estimates: dict[str, np.ndarray] | Mapping[str, np.ndarray],
    proxy_cols: list[str],
) -> dict[str, float]:
    """Patton-style mean QLIKE vs lead robust consensus of proxy_cols.
    One scalar per estimator column (sorted ascending by loss).
    Accepts panel dict; DataFrame coerced at boundary only.
    """

def expanding_oos(
    y: np.ndarray,
    X: np.ndarray,
    model_factory,
    min_train: int,
) -> dict[str, np.ndarray]:
    """Chronological expanding-window OOS.
    Keys: ``y_true``, ``y_hat``, ``resid``; optional length-1 ``mse``/``mae``/``qlike``/``n_oos``.
    """

def oos_to_frame(oos: dict[str, np.ndarray], index=None) -> pd.DataFrame:
    """Optional notebook helper; imports pandas inside."""
```

---

## `vf.features` (Phase 2 primary; stub in Phase 1)

```python
def har_lags(rv: np.ndarray) -> np.ndarray: ...  # optional alias path
# Jump-share features deferred to Batch 4 / Phase 2
```

HAR design matrix construction for Phase 1 lives in `models.har_design` (below).
Numpy-first: no pandas in core feature construction.

---

## `vf.models` (Phase 1)

```python
def har_design(rv: np.ndarray, dates: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """HAR feature matrix X, target y, and aligned datetime64 index (drop incomplete lags)."""

def fit_har(X: np.ndarray, y: np.ndarray) -> Any:
    """OLS / sklearn-compatible estimator with .predict(X)."""
```

Phase 2 (Batch 2) additions — signatures reserved, not required for Batch 1:

```python
def fit_ridge(X: np.ndarray, y: np.ndarray, **kwargs) -> Any: ...
def fit_krr(X: np.ndarray, y: np.ndarray, **kwargs) -> Any: ...
```

---

## Public re-exports (`vf.__init__`)

After Batch 1 integrator, these must import cleanly:

```python
from vf import rv, tsrv, medrv, daily_measure_panel, qlike, har_design
```

Also expected when implemented: `bpv`, `rv_subsampled`, `realized_kernel_parzen`, `ticks_to_last_price`, `log_prices`, `lead_proxy_loss`, `expanding_oos`, `fit_har`, `PriceGrid`, `panel_to_frame`.

Stub modules may leave `__all__: list[str, ...] = ()` until filled. `har_design` / `fit_har` remain stubs until Batch 2.

---

## Testing / smoke (integrator, not Batch 0)

- Synthetic GBM / Brownian log-price path through `rv`, `tsrv`, `realized_kernel_parzen` (numpy arrays)
- Optional 1 cached BTC day under `papers/vol-forecast/data/` or repo `data/`
- No long Vision downloads in CI/smoke if cache is absent — skip real-day branch
- Do not modify paper notebooks or PDFs
