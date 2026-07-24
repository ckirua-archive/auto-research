"""Causal information scan for BTCUSDT microstructure and market-making features.

No notebooks and no live downloads. The script consumes cached Binance Vision
aggTrades/bookDepth, runs chronological information/model experiments, and
writes CSV/JSON/PNG artifacts.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


TIMEFRAMES: dict[str, int] = {"5s": 5, "30s": 30, "1min": 60, "5min": 300}
NATIVE_HORIZONS: tuple[int, ...] = (1, 3, 12)
PRICE_FEATURES: tuple[str, ...] = (
    "ret_1",
    "ret_3",
    "ret_12",
    "rv_12",
    "range_bps",
    "amihud",
    "intensity_z",
    "notional_z",
    "tod_sin",
    "tod_cos",
)
FLOW_FEATURES: tuple[str, ...] = (
    "flow_1",
    "flow_3",
    "flow_12",
    "count_imbalance",
    "mean_trade_notional_z",
    "flow_x_ret",
)
DEPTH_FEATURES: tuple[str, ...] = (
    "depth_imbalance_1",
    "depth_imbalance_2",
    "depth_imbalance_3",
    "depth_imbalance_4",
    "depth_imbalance_5",
    "log_depth_1",
    "depth_slope",
    "flow_x_depth_1",
)


@dataclass(frozen=True)
class Split:
    train: np.ndarray
    test: np.ndarray
    name: str


def find_repo_root(start: Path) -> Path:
    for path in (start.resolve(), *start.resolve().parents):
        if (path / "data").exists() and (path / "papers").exists():
            return path
    raise RuntimeError("Could not locate repo root containing data/ and papers/")


def widest_cache(data_dir: Path, pattern: str) -> Path:
    paths = list(data_dir.glob(pattern))
    if not paths:
        raise FileNotFoundError(f"No cache matching {pattern} under {data_dir}")
    return max(paths, key=lambda path: path.stat().st_size)


def load_trades(data_dir: Path) -> tuple[pd.DataFrame, Path]:
    path = widest_cache(data_dir, "BTCUSDT_aggTrades_*.parquet")
    cols = ["price", "quantity", "transact_time", "is_buyer_maker"]
    trades = pd.read_parquet(path, columns=cols)
    trades["transact_time"] = pd.to_datetime(trades["transact_time"], utc=True)
    trades["price"] = pd.to_numeric(trades["price"], errors="coerce")
    trades["quantity"] = pd.to_numeric(trades["quantity"], errors="coerce")
    trades = trades.dropna().sort_values("transact_time").set_index("transact_time")
    direction = np.where(trades["is_buyer_maker"].astype(bool), -1.0, 1.0)
    trades["notional"] = trades["price"] * trades["quantity"]
    trades["signed_notional"] = trades["notional"] * direction
    trades["signed_qty"] = trades["quantity"] * direction
    trades["buy_count"] = (direction > 0).astype(np.int32)
    trades["sell_count"] = (direction < 0).astype(np.int32)
    trades["trade_count"] = np.ones(len(trades), dtype=np.int32)
    return trades, path


def load_depth(data_dir: Path) -> pd.DataFrame:
    paths = list(data_dir.glob("BTCUSDT_bookDepth_*.parquet"))
    if not paths:
        return pd.DataFrame()
    depth = pd.concat(
        [pd.read_parquet(path, columns=["timestamp", "percentage", "notional"]) for path in paths],
        ignore_index=True,
    ).drop_duplicates()
    depth["timestamp"] = pd.to_datetime(depth["timestamp"], utc=True)
    return depth.sort_values("timestamp")


def rolling_zscore(series: pd.Series, window: int) -> pd.Series:
    min_periods = max(6, window // 4)
    mean = series.rolling(window, min_periods=min_periods).mean()
    std = series.rolling(window, min_periods=min_periods).std()
    return (series - mean) / std.replace(0.0, np.nan)


def depth_feature_frame(depth: pd.DataFrame) -> pd.DataFrame:
    if depth.empty:
        return pd.DataFrame()
    pivot = depth.pivot_table(
        index="timestamp", columns="percentage", values="notional", aggfunc="last"
    ).sort_index()
    out = pd.DataFrame(index=pivot.index)
    for level in range(1, 6):
        bid = pivot.get(-level)
        ask = pivot.get(level)
        if bid is not None and ask is not None:
            out[f"depth_imbalance_{level}"] = (bid - ask) / (bid + ask)
    if -1 in pivot and 1 in pivot:
        out["log_depth_1"] = np.log1p(pivot[-1] + pivot[1])
    if all(level in pivot for level in (-1, 1, -5, 5)):
        inner = pivot[-1] + pivot[1]
        outer = pivot[-5] + pivot[5]
        out["depth_slope"] = np.log(inner.clip(lower=1.0) / outer.clip(lower=1.0))
    return out.replace([np.inf, -np.inf], np.nan)


def build_panel(
    trades: pd.DataFrame,
    depth_features: pd.DataFrame,
    freq: str,
    seconds: int,
) -> pd.DataFrame:
    price = trades["price"].resample(freq, label="right", closed="right").ohlc()
    sums = trades[
        [
            "notional",
            "signed_notional",
            "quantity",
            "signed_qty",
            "buy_count",
            "sell_count",
            "trade_count",
        ]
    ].resample(freq, label="right", closed="right").sum()
    panel = price.join(sums).dropna(subset=["close"])
    ret = np.log(panel["close"]).diff()
    one_hour = max(12, int(np.ceil(3600 / seconds)))

    panel["ret_1"] = ret
    panel["ret_3"] = np.log(panel["close"] / panel["close"].shift(3))
    panel["ret_12"] = np.log(panel["close"] / panel["close"].shift(12))
    panel["rv_12"] = np.sqrt(ret.pow(2).rolling(12, min_periods=6).sum())
    panel["range_bps"] = (panel["high"] / panel["low"] - 1.0) * 1e4
    panel["flow_1"] = panel["signed_notional"] / panel["notional"].replace(0.0, np.nan)
    for window in (3, 12):
        signed = panel["signed_notional"].rolling(window, min_periods=max(2, window // 2)).sum()
        total = panel["notional"].rolling(window, min_periods=max(2, window // 2)).sum()
        panel[f"flow_{window}"] = signed / total.replace(0.0, np.nan)
    panel["count_imbalance"] = (
        (panel["buy_count"] - panel["sell_count"])
        / panel["trade_count"].replace(0.0, np.nan)
    )
    panel["intensity_z"] = rolling_zscore(np.log1p(panel["trade_count"]), one_hour)
    panel["notional_z"] = rolling_zscore(np.log1p(panel["notional"]), one_hour)
    mean_trade_notional = panel["notional"] / panel["trade_count"].replace(0.0, np.nan)
    panel["mean_trade_notional_z"] = rolling_zscore(np.log1p(mean_trade_notional), one_hour)
    panel["amihud"] = ret.abs() / panel["notional"].replace(0.0, np.nan) * 1e9
    panel["flow_x_ret"] = panel["flow_1"] * panel["ret_1"]
    seconds_of_day = (
        panel.index.hour * 3600 + panel.index.minute * 60 + panel.index.second
    )
    angle = 2.0 * np.pi * seconds_of_day / 86400.0
    panel["tod_sin"] = np.sin(angle)
    panel["tod_cos"] = np.cos(angle)

    if not depth_features.empty:
        aligned = depth_features.reindex(panel.index, method="ffill", tolerance=pd.Timedelta("2min"))
        panel = panel.join(aligned)
        if "depth_imbalance_1" in panel:
            panel["flow_x_depth_1"] = panel["flow_1"] * panel["depth_imbalance_1"]

    for steps in NATIVE_HORIZONS:
        panel[f"target_return_{steps}"] = np.log(panel["close"].shift(-steps) / panel["close"])
        panel[f"target_abs_{steps}"] = panel[f"target_return_{steps}"].abs()
    return panel.replace([np.inf, -np.inf], np.nan)


def day_split(index: pd.DatetimeIndex) -> Split:
    days = pd.Index(index.normalize().unique()).sort_values()
    if len(days) < 2:
        raise ValueError("Need at least two UTC days for chronological day split")
    return Split(
        train=np.asarray(index.normalize() == days[0]),
        test=np.asarray(index.normalize() == days[1]),
        name=f"train_{days[0].date()}_test_{days[1].date()}",
    )


def intraday_depth_split(index: pd.DatetimeIndex, available: np.ndarray) -> Split:
    valid_positions = np.flatnonzero(available)
    if len(valid_positions) < 100:
        raise ValueError("Insufficient depth overlap")
    midpoint = valid_positions[len(valid_positions) // 2]
    train = available.copy()
    train[midpoint:] = False
    test = available.copy()
    test[:midpoint] = False
    return Split(train=train, test=test, name="depth_overlap_first_half_second_half")


def quantile_edges(values: np.ndarray, bins: int = 5) -> np.ndarray:
    finite = values[np.isfinite(values)]
    if len(finite) < bins * 4:
        return np.array([], dtype=float)
    edges = np.unique(np.quantile(finite, np.linspace(0.0, 1.0, bins + 1)[1:-1]))
    return edges


def discretize(values: np.ndarray, edges: np.ndarray) -> np.ndarray:
    return np.searchsorted(edges, values, side="right").astype(np.int16)


def mutual_information(x: np.ndarray, y: np.ndarray) -> float:
    x = np.asarray(x, dtype=np.int64)
    y = np.asarray(y, dtype=np.int64)
    if len(x) == 0:
        return float("nan")
    nx = int(x.max()) + 1
    ny = int(y.max()) + 1
    joint = np.bincount(x * ny + y, minlength=nx * ny).reshape(nx, ny).astype(float)
    joint /= joint.sum()
    px = joint.sum(axis=1, keepdims=True)
    py = joint.sum(axis=0, keepdims=True)
    expected = px @ py
    mask = joint > 0
    return float(np.sum(joint[mask] * np.log2(joint[mask] / expected[mask])))


def conditional_mutual_information(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
    total = 0.0
    for state in np.unique(z):
        mask = z == state
        if mask.sum() >= 20:
            total += float(mask.mean()) * mutual_information(x[mask], y[mask])
    return total


def block_permutation_pvalue(
    x: np.ndarray,
    y: np.ndarray,
    observed: float,
    block_size: int,
    permutations: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    n = len(y)
    blocks = [np.arange(start, min(start + block_size, n)) for start in range(0, n, block_size)]
    null = np.empty(permutations, dtype=float)
    for i in range(permutations):
        order = rng.permutation(len(blocks))
        permuted = np.concatenate([y[blocks[j]] for j in order])
        null[i] = mutual_information(x, permuted)
    pvalue = (1.0 + np.count_nonzero(null >= observed)) / (permutations + 1.0)
    return float(pvalue), float(observed - null.mean())


def benjamini_hochberg(pvalues: Iterable[float]) -> np.ndarray:
    p = np.asarray(list(pvalues), dtype=float)
    q = np.full_like(p, np.nan)
    finite_idx = np.flatnonzero(np.isfinite(p))
    if not len(finite_idx):
        return q
    order = finite_idx[np.argsort(p[finite_idx])]
    ranked = p[order] * len(order) / np.arange(1, len(order) + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    q[order] = np.minimum(ranked, 1.0)
    return q


def information_scan(
    panel: pd.DataFrame,
    timeframe: str,
    seconds: int,
    features: list[str],
    split: Split,
    permutations: int,
    rng: np.random.Generator,
) -> list[dict[str, float | str | int]]:
    rows: list[dict[str, float | str | int]] = []
    lagged_vol = panel["rv_12"].to_numpy(float)
    for steps in NATIVE_HORIZONS:
        # Preserve at least four overlapping target horizons per shuffled block.
        block_size = max(2, int(np.ceil(300 / seconds)), 4 * steps)
        future_return = panel[f"target_return_{steps}"].to_numpy(float)
        target_specs = {
            "direction": future_return,
            "absolute_return": np.abs(future_return),
        }
        for feature in features:
            if feature not in panel:
                continue
            values = panel[feature].to_numpy(float)
            for target_kind, target_continuous in target_specs.items():
                valid_train = (
                    split.train
                    & np.isfinite(values)
                    & np.isfinite(target_continuous)
                    & np.isfinite(lagged_vol)
                )
                valid_test = (
                    split.test
                    & np.isfinite(values)
                    & np.isfinite(target_continuous)
                    & np.isfinite(lagged_vol)
                )
                if valid_train.sum() < 100 or valid_test.sum() < 100:
                    continue
                x_edges = quantile_edges(values[valid_train])
                vol_edges = quantile_edges(lagged_vol[valid_train], bins=3)
                if len(x_edges) < 2 or len(vol_edges) < 1:
                    continue
                x_test = discretize(values[valid_test], x_edges)
                if target_kind == "direction":
                    y_test = (target_continuous[valid_test] > 0).astype(np.int16)
                else:
                    threshold = float(np.median(target_continuous[valid_train]))
                    y_test = (
                        target_continuous[valid_test] > threshold
                    ).astype(np.int16)
                z_test = discretize(lagged_vol[valid_test], vol_edges)
                observed = mutual_information(x_test, y_test)
                pvalue, corrected = block_permutation_pvalue(
                    x_test, y_test, observed, block_size, permutations, rng
                )
                feature_train = values[valid_train]
                target_train = target_continuous[valid_train]
                low = feature_train <= np.quantile(feature_train, 0.2)
                high = feature_train >= np.quantile(feature_train, 0.8)
                orientation = (
                    np.sign(target_train[high].mean() - target_train[low].mean())
                    or 1.0
                )
                low_test = x_test == 0
                high_test = x_test == len(x_edges)
                if low_test.any() and high_test.any():
                    spread = orientation * (
                        target_continuous[valid_test][high_test].mean()
                        - target_continuous[valid_test][low_test].mean()
                    )
                else:
                    spread = float("nan")
                rows.append(
                    {
                        "timeframe": timeframe,
                        "seconds": seconds,
                        "horizon_steps": steps,
                        "horizon_seconds": steps * seconds,
                        "target_kind": target_kind,
                        "feature": feature,
                        "split": split.name,
                        "n_train": int(valid_train.sum()),
                        "n_test": int(valid_test.sum()),
                        "mi_bits": observed,
                        "mi_bias_corrected_bits": corrected,
                        "cmi_given_vol_bits": conditional_mutual_information(
                            x_test, y_test, z_test
                        ),
                        "permutation_p": pvalue,
                        "oos_oriented_q5_q1_bps": spread * 1e4,
                    }
                )
    return rows


def daily_feature_stability(
    panel: pd.DataFrame,
    timeframe: str,
    seconds: int,
    features: list[str],
) -> list[dict[str, float | str | int]]:
    """Within-day rank IC and quintile spread; no cross-day pooling."""
    rows: list[dict[str, float | str | int]] = []
    days = pd.Index(panel.index.normalize().unique()).sort_values()
    for steps in NATIVE_HORIZONS:
        target = panel[f"target_return_{steps}"].to_numpy(float)
        for feature in features:
            if feature not in panel:
                continue
            values = panel[feature].to_numpy(float)
            for day in days:
                valid = (
                    np.asarray(panel.index.normalize() == day)
                    & np.isfinite(values)
                    & np.isfinite(target)
                )
                if valid.sum() < 50:
                    continue
                x = values[valid]
                y = target[valid]
                x_rank = pd.Series(x).rank(method="average").to_numpy()
                y_rank = pd.Series(y).rank(method="average").to_numpy()
                rank_ic = (
                    float(np.corrcoef(x_rank, y_rank)[0, 1])
                    if np.std(x_rank) > 0 and np.std(y_rank) > 0
                    else float("nan")
                )
                low = x <= np.quantile(x, 0.2)
                high = x >= np.quantile(x, 0.8)
                spread = float(y[high].mean() - y[low].mean())
                rows.append(
                    {
                        "timeframe": timeframe,
                        "seconds": seconds,
                        "horizon_steps": steps,
                        "horizon_seconds": steps * seconds,
                        "feature": feature,
                        "day": str(day.date()),
                        "n": int(valid.sum()),
                        "rank_ic": rank_ic,
                        "q5_q1_bps": spread * 1e4,
                    }
                )
    return rows


def regression_metrics(y: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    finite = np.isfinite(y) & np.isfinite(pred)
    y = y[finite]
    pred = pred[finite]
    if len(y) < 20:
        return {key: float("nan") for key in ("r2_zero", "corr", "auc", "hit_rate", "gross_bps", "break_even_cost_bps")}
    denom = np.sum(np.square(y))
    r2_zero = 1.0 - np.sum(np.square(y - pred)) / denom if denom > 0 else float("nan")
    corr = np.corrcoef(y, pred)[0, 1] if np.std(pred) > 0 else float("nan")
    direction = y > 0
    auc = roc_auc_score(direction, pred) if len(np.unique(direction)) == 2 else float("nan")
    position = np.sign(pred)
    gross = position * y
    turnover = np.abs(np.diff(np.r_[0.0, position])).sum()
    return {
        "r2_zero": float(r2_zero),
        "corr": float(corr),
        "auc": float(auc),
        "hit_rate": float(np.mean(position == np.sign(y))),
        "gross_bps": float(np.sum(gross) * 1e4),
        "break_even_cost_bps": float(np.sum(gross) / turnover * 1e4) if turnover > 0 else float("nan"),
    }


def model_scan(
    panel: pd.DataFrame,
    timeframe: str,
    split: Split,
    feature_sets: dict[str, list[str]],
) -> list[dict[str, float | str | int]]:
    target = panel["target_return_1"].to_numpy(float)
    rows: list[dict[str, float | str | int]] = []
    for set_name, features in feature_sets.items():
        available = [feature for feature in features if feature in panel]
        if not available:
            continue
        X = panel[available].to_numpy(float)
        valid = np.isfinite(target)
        train = split.train & valid
        test = split.test & valid
        if train.sum() < 200 or test.sum() < 100:
            continue
        X_train, X_test = X[train], X[test]
        y_train, y_test = target[train], target[test]
        models = {
            "ridge": make_pipeline(
                SimpleImputer(strategy="median"),
                StandardScaler(),
                RidgeCV(alphas=np.logspace(-4, 4, 17), cv=TimeSeriesSplit(5)),
            ),
            "hist_gb": make_pipeline(
                SimpleImputer(strategy="median"),
                HistGradientBoostingRegressor(
                    max_depth=3,
                    max_iter=150,
                    learning_rate=0.04,
                    l2_regularization=1.0,
                    random_state=7,
                ),
            ),
        }
        for model_name, model in models.items():
            model.fit(X_train, y_train)
            pred = model.predict(X_test)
            rows.append(
                {
                    "timeframe": timeframe,
                    "split": split.name,
                    "feature_set": set_name,
                    "model": model_name,
                    "n_train": int(train.sum()),
                    "n_test": int(test.sum()),
                    **regression_metrics(y_test, pred),
                }
            )
    return rows


def quote_filter_scan(
    panel: pd.DataFrame,
    timeframe: str,
    split: Split,
    features: list[str],
    maker_fee_bps: float = 2.0,
) -> list[dict[str, float | str | int]]:
    """Test whether a day-ahead-trained return score filters toxic quote sides."""
    available = [feature for feature in features if feature in panel]
    target = panel["target_return_1"].to_numpy(float)
    X = panel[available].to_numpy(float)
    valid = np.isfinite(target)
    train = split.train & valid
    test = split.test & valid
    if train.sum() < 200 or test.sum() < 100:
        return []
    model = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        RidgeCV(alphas=np.logspace(-4, 4, 17), cv=TimeSeriesSplit(5)),
    )
    model.fit(X[train], target[train])
    pred_train = model.predict(X[train])
    pred = np.full(len(panel), np.nan, dtype=float)
    pred[test] = model.predict(X[test])

    mid = panel["close"].to_numpy(float)
    next_low = panel["low"].shift(-1).to_numpy(float)
    next_high = panel["high"].shift(-1).to_numpy(float)
    rows: list[dict[str, float | str | int]] = []
    for half_spread_bps in (3.0, 5.0, 8.0, 12.0):
        bid = mid * (1.0 - half_spread_bps * 1e-4)
        ask = mid * (1.0 + half_spread_bps * 1e-4)
        bid_touch = next_low <= bid
        ask_touch = next_high >= ask
        for markout_steps in NATIVE_HORIZONS:
            future_mid = panel["close"].shift(-markout_steps).to_numpy(float)
            base_valid = (
                test
                & np.isfinite(pred)
                & np.isfinite(future_mid)
                & np.isfinite(next_low)
                & np.isfinite(next_high)
            )
            baseline_fills = int(
                np.count_nonzero(base_valid & bid_touch)
                + np.count_nonzero(base_valid & ask_touch)
            )
            for confidence_quantile in (-1.0, 0.0, 0.5, 0.75, 0.9):
                if confidence_quantile < 0:
                    threshold = float("inf")
                    gate = "both_sides"
                else:
                    threshold = float(np.quantile(np.abs(pred_train), confidence_quantile))
                    gate = f"ridge_gate_q{int(confidence_quantile * 100):02d}"
                strong_up = pred > threshold
                strong_down = pred < -threshold
                allow_bid = ~strong_down
                allow_ask = ~strong_up
                bid_fill = base_valid & bid_touch & allow_bid
                ask_fill = base_valid & ask_touch & allow_ask
                bid_markout = (
                    (future_mid[bid_fill] / bid[bid_fill] - 1.0) * 1e4
                    - maker_fee_bps
                )
                ask_markout = (
                    (ask[ask_fill] - future_mid[ask_fill]) / ask[ask_fill] * 1e4
                    - maker_fee_bps
                )
                marks = np.concatenate([bid_markout, ask_markout])
                rows.append(
                    {
                        "timeframe": timeframe,
                        "split": split.name,
                        "gate": gate,
                        "half_spread_bps": half_spread_bps,
                        "markout_steps": markout_steps,
                        "fills": len(marks),
                        "baseline_fills": baseline_fills,
                        "fill_participation": len(marks) / baseline_fills if baseline_fills else float("nan"),
                        "mean_markout_bps": float(np.mean(marks)) if len(marks) else float("nan"),
                        "total_markout_bps": float(np.sum(marks)),
                        "positive_markout_rate": float(np.mean(marks > 0)) if len(marks) else float("nan"),
                    }
                )
    return rows


def plot_information(info: pd.DataFrame, output_dir: Path) -> None:
    selected = info[
        info["horizon_steps"].eq(1) & info["target_kind"].eq("direction")
    ].copy()
    pivot = selected.pivot_table(
        index="feature", columns="timeframe", values="mi_bias_corrected_bits", aggfunc="mean"
    ).fillna(0.0)
    ordered_columns = [name for name in TIMEFRAMES if name in pivot.columns]
    pivot = pivot.reindex(columns=ordered_columns)
    fig, ax = plt.subplots(figsize=(9, max(5, 0.35 * len(pivot))))
    image = ax.imshow(pivot.to_numpy(), aspect="auto", cmap="coolwarm")
    ax.set_xticks(range(len(pivot.columns)), pivot.columns)
    ax.set_yticks(range(len(pivot.index)), pivot.index)
    ax.set_title("Bias-corrected OOS MI with next-bar direction")
    fig.colorbar(image, ax=ax, label="bits above block-permutation mean")
    fig.tight_layout()
    fig.savefig(output_dir / "information_heatmap.png", dpi=160)
    plt.close(fig)

    top = info.sort_values("mi_bias_corrected_bits", ascending=False).head(25).copy()
    labels = (
        top["feature"] + " | " + top["target_kind"] + " | "
        + top["timeframe"] + " | " + top["horizon_seconds"].astype(str) + "s"
    )
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = np.where(top["q_value"] <= 0.10, "tab:green", "tab:gray")
    ax.barh(labels[::-1], top["mi_bias_corrected_bits"][::-1], color=colors[::-1])
    ax.set_xlabel("bias-corrected MI bits")
    ax.set_title("Top OOS information candidates; green = BH q ≤ 10%")
    fig.tight_layout()
    fig.savefig(output_dir / "top_information_candidates.png", dpi=160)
    plt.close(fig)


def plot_models(models: pd.DataFrame, output_dir: Path) -> None:
    labels = (
        models["timeframe"] + " | " + models["feature_set"] + " | " + models["model"]
    )
    order = np.argsort(models["break_even_cost_bps"].to_numpy())
    fig, axes = plt.subplots(1, 2, figsize=(15, max(6, 0.25 * len(models))))
    axes[0].barh(labels.iloc[order], models["corr"].iloc[order])
    axes[0].axvline(0, color="black", linewidth=1)
    axes[0].set_title("Chronological OOS return correlation")
    axes[1].barh(labels.iloc[order], models["break_even_cost_bps"].iloc[order])
    axes[1].axvline(0, color="black", linewidth=1)
    axes[1].set_title("Gross break-even one-way cost")
    axes[1].set_xlabel("basis points per unit turnover")
    fig.tight_layout()
    fig.savefig(output_dir / "oos_model_relevance.png", dpi=160)
    plt.close(fig)


def run(args: argparse.Namespace) -> None:
    root = find_repo_root(Path.cwd())
    data_dir = Path(args.data_dir).resolve() if args.data_dir else root / "data"
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    trades, trade_path = load_trades(data_dir)
    depth = load_depth(data_dir)
    depth_features = depth_feature_frame(depth)
    print(f"Trades: {trade_path.name} rows={len(trades):,}")
    print(f"Range: {trades.index.min()} -> {trades.index.max()}")
    print(f"Depth rows={len(depth):,}; derived snapshots={len(depth_features):,}")

    all_info: list[dict[str, float | str | int]] = []
    all_models: list[dict[str, float | str | int]] = []
    all_stability: list[dict[str, float | str | int]] = []
    all_quotes: list[dict[str, float | str | int]] = []
    panel_stats: list[dict[str, float | str | int]] = []

    for timeframe, seconds in TIMEFRAMES.items():
        panel = build_panel(trades, depth_features, timeframe, seconds)
        split = day_split(panel.index)
        trade_feature_list = [*PRICE_FEATURES, *FLOW_FEATURES]
        all_info.extend(
            information_scan(
                panel,
                timeframe,
                seconds,
                trade_feature_list,
                split,
                args.permutations,
                rng,
            )
        )
        all_stability.extend(
            daily_feature_stability(
                panel, timeframe, seconds, trade_feature_list
            )
        )
        trade_sets = {
            "price": list(PRICE_FEATURES),
            "flow": list(FLOW_FEATURES),
            "price+flow": trade_feature_list,
        }
        all_models.extend(model_scan(panel, timeframe, split, trade_sets))
        all_quotes.extend(
            quote_filter_scan(
                panel, timeframe, split, trade_feature_list
            )
        )

        available_depth = np.isfinite(panel.get("depth_imbalance_1", pd.Series(index=panel.index, dtype=float)).to_numpy())
        if available_depth.sum() >= 200:
            depth_split = intraday_depth_split(panel.index, available_depth)
            depth_list = [feature for feature in DEPTH_FEATURES if feature in panel]
            all_info.extend(
                information_scan(
                    panel,
                    timeframe,
                    seconds,
                    depth_list,
                    depth_split,
                    args.permutations,
                    rng,
                )
            )
            all_models.extend(
                model_scan(
                    panel,
                    timeframe,
                    depth_split,
                    {
                        "price+flow": trade_feature_list,
                        "price+flow+depth": [*trade_feature_list, *depth_list],
                        "depth": depth_list,
                    },
                )
            )
        panel_stats.append(
            {
                "timeframe": timeframe,
                "rows": len(panel),
                "trade_train": int(split.train.sum()),
                "trade_test": int(split.test.sum()),
                "depth_rows": int(available_depth.sum()),
            }
        )
        print(f"Completed {timeframe}: rows={len(panel):,}, depth={available_depth.sum():,}")

    info = pd.DataFrame(all_info)
    info["q_value"] = benjamini_hochberg(info["permutation_p"])
    models = pd.DataFrame(all_models)
    stats = pd.DataFrame(panel_stats)
    quotes = pd.DataFrame(all_quotes)
    baseline_quote = quotes[
        quotes["gate"].eq("both_sides")
    ][
        [
            "timeframe",
            "half_spread_bps",
            "markout_steps",
            "mean_markout_bps",
            "total_markout_bps",
        ]
    ].rename(
        columns={
            "mean_markout_bps": "baseline_mean_markout_bps",
            "total_markout_bps": "baseline_total_markout_bps",
        }
    )
    quotes = quotes.merge(
        baseline_quote,
        on=["timeframe", "half_spread_bps", "markout_steps"],
        how="left",
    )
    quotes["mean_markout_improvement_bps"] = (
        quotes["mean_markout_bps"] - quotes["baseline_mean_markout_bps"]
    )
    quotes["total_markout_improvement_bps"] = (
        quotes["total_markout_bps"] - quotes["baseline_total_markout_bps"]
    )
    stability = pd.DataFrame(all_stability)
    stability_summary = stability.groupby(
        ["timeframe", "horizon_steps", "horizon_seconds", "feature"],
        as_index=False,
    ).agg(
        days=("day", "nunique"),
        mean_rank_ic=("rank_ic", "mean"),
        mean_abs_rank_ic=("rank_ic", lambda x: float(np.mean(np.abs(x)))),
        min_rank_ic=("rank_ic", "min"),
        max_rank_ic=("rank_ic", "max"),
        mean_q5_q1_bps=("q5_q1_bps", "mean"),
    )
    stability_summary["ic_sign_consistent"] = (
        stability_summary["min_rank_ic"] * stability_summary["max_rank_ic"] > 0
    )
    info.to_csv(output_dir / "information_scan.csv", index=False)
    models.to_csv(output_dir / "model_scan.csv", index=False)
    stats.to_csv(output_dir / "panel_stats.csv", index=False)
    stability.to_csv(output_dir / "daily_feature_stability.csv", index=False)
    stability_summary.to_csv(output_dir / "stability_summary.csv", index=False)
    quotes.to_csv(output_dir / "quote_filter_scan.csv", index=False)
    plot_information(info, output_dir)
    plot_models(models, output_dir)

    stable_plot = stability_summary[
        stability_summary["ic_sign_consistent"]
    ].nlargest(25, "mean_abs_rank_ic")
    fig, ax = plt.subplots(figsize=(10, 8))
    stable_labels = (
        stable_plot["feature"] + " | " + stable_plot["timeframe"]
        + " | " + stable_plot["horizon_seconds"].astype(str) + "s"
    )
    ax.barh(stable_labels[::-1], stable_plot["mean_rank_ic"][::-1])
    ax.axvline(0, color="black", linewidth=1)
    ax.set_title("Same-sign within-day rank IC candidates")
    ax.set_xlabel("mean daily rank IC")
    fig.tight_layout()
    fig.savefig(output_dir / "stable_daily_rank_ic.png", dpi=160)
    plt.close(fig)
    quote_plot = quotes[
        quotes["half_spread_bps"].eq(5.0)
        & quotes["markout_steps"].eq(3)
        & ~quotes["gate"].eq("both_sides")
    ]
    quote_pivot = quote_plot.pivot_table(
        index="gate",
        columns="timeframe",
        values="mean_markout_improvement_bps",
    ).reindex(columns=TIMEFRAMES)
    fig, ax = plt.subplots(figsize=(10, 5))
    quote_pivot.plot.bar(ax=ax)
    ax.axhline(0, color="black", linewidth=1)
    ax.set_title("Ridge side-filter improvement: 5 bp quotes, 3-step markout")
    ax.set_ylabel("mean fill markout improvement (bp)")
    fig.tight_layout()
    fig.savefig(output_dir / "quote_filter_improvement.png", dpi=160)
    plt.close(fig)

    significant = info[
        info["q_value"].le(0.10) & info["mi_bias_corrected_bits"].gt(0)
    ].sort_values("mi_bias_corrected_bits", ascending=False)
    robust_trade = significant[
        significant["target_kind"].eq("direction")
        & significant["split"].str.startswith("train_")
        & significant["oos_oriented_q5_q1_bps"].gt(0)
    ].merge(
        stability_summary,
        on=["timeframe", "horizon_steps", "horizon_seconds", "feature"],
        how="left",
    )
    robust_trade = robust_trade[
        robust_trade["ic_sign_consistent"].fillna(False)
    ].sort_values("mi_bias_corrected_bits", ascending=False)
    unvalidated_depth = significant[
        significant["split"].str.startswith("depth_")
    ].sort_values("mi_bias_corrected_bits", ascending=False)
    volatility_information = significant[
        significant["target_kind"].eq("absolute_return")
    ].sort_values("mi_bias_corrected_bits", ascending=False)
    best_models = models.sort_values("corr", ascending=False).head(12)
    viable_quote_filters = quotes[
        ~quotes["gate"].eq("both_sides")
        & quotes["fill_participation"].ge(0.25)
    ].sort_values("mean_markout_improvement_bps", ascending=False)
    summary = {
        "trade_cache": trade_path.name,
        "trade_rows": len(trades),
        "depth_rows": len(depth),
        "permutations": args.permutations,
        "information_tests": len(info),
        "bh_q10_positive_tests": len(significant),
        "robust_trade_candidates": len(robust_trade),
        "same_day_depth_candidates": len(unvalidated_depth),
        "top_information": significant.head(20).to_dict(orient="records"),
        "robust_trade_information": robust_trade.head(20).to_dict(orient="records"),
        "unvalidated_same_day_depth_information": unvalidated_depth.head(20).to_dict(orient="records"),
        "top_future_volatility_information": volatility_information.head(20).to_dict(orient="records"),
        "top_models_by_oos_corr": best_models.to_dict(orient="records"),
        "top_quote_filters": viable_quote_filters.head(20).to_dict(orient="records"),
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")

    print("\nTop bias-corrected information candidates:")
    print(
        info.sort_values("mi_bias_corrected_bits", ascending=False)[
            [
                "timeframe",
                "horizon_seconds",
                "target_kind",
                "feature",
                "split",
                "mi_bias_corrected_bits",
                "permutation_p",
                "q_value",
                "oos_oriented_q5_q1_bps",
            ]
        ].head(20).to_string(index=False)
    )
    print("\nTrade candidates surviving MI, economics, and daily IC sign checks:")
    if robust_trade.empty:
        print("None")
    else:
        print(
            robust_trade[
                [
                    "timeframe",
                    "horizon_seconds",
                    "target_kind",
                    "feature",
                    "mi_bias_corrected_bits",
                    "q_value",
                    "oos_oriented_q5_q1_bps",
                    "mean_rank_ic",
                ]
            ].head(20).to_string(index=False)
        )
    print("\nTop chronological OOS model results:")
    print(
        models.sort_values("corr", ascending=False)[
            [
                "timeframe",
                "split",
                "feature_set",
                "model",
                "corr",
                "auc",
                "r2_zero",
                "break_even_cost_bps",
            ]
        ].head(20).to_string(index=False)
    )
    print("\nBest quote-side filters with at least 25% fill participation:")
    print(
        viable_quote_filters[
            [
                "timeframe",
                "gate",
                "half_spread_bps",
                "markout_steps",
                "fill_participation",
                "mean_markout_bps",
                "mean_markout_improvement_bps",
                "total_markout_improvement_bps",
            ]
        ].head(20).to_string(index=False)
    )
    print(f"\nArtifacts: {output_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--output-dir", default="artifacts/mm_information")
    parser.add_argument("--permutations", type=int, default=99)
    parser.add_argument("--seed", type=int, default=20260724)
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args())
