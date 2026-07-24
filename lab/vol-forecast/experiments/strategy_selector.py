"""Walk-forward model selection and conservative BTCUSDT maker simulation.

Consumes cached Binance Vision aggregate trades. Models, strategy parameters, and
selector metrics are evaluated chronologically; no live downloads. The touch-fill
simulator resolves same-bar bid/ask ambiguity against the strategy and liquidates
inventory at every evaluation-block boundary.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from itertools import product
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve()
LAB = HERE.parents[1]
REPO = next(path for path in (LAB, *LAB.parents) if (path / "data").exists() and (path / "papers").exists())
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
import mm_information as mm

FEATURE_SETS: dict[str, list[str]] = {
    "all": [*mm.PRICE_FEATURES, *mm.FLOW_FEATURES],
    "compact": ["count_imbalance", "ret_1", "range_bps", "rv_12", "flow_1"],
    "flow": list(mm.FLOW_FEATURES),
}
MODEL_NAMES = ("ridge", "hist_gb")
METRIC_FEATURES = (
    "model_corr",
    "model_auc",
    "model_r2_zero",
    "model_break_even_cost_bps",
    "abs_corr",
    "abs_mae_bps",
    "trailing_edge_bps",
    "trailing_mean_utility",
    "trailing_drawdown_bps",
    "trailing_fills",
    "profitable_fold_rate",
    "half_spread_bps",
    "gate_quantile",
    "vol_widen_bps",
    "inventory_skew_bps",
)


@dataclass(frozen=True)
class Fold:
    fold: int
    train_end: int
    test_start: int
    test_end: int
    start: pd.Timestamp
    end: pd.Timestamp


@dataclass(frozen=True)
class StrategyConfig:
    model_id: str
    half_spread_bps: float
    gate_quantile: float
    vol_widen_bps: float
    inventory_skew_bps: float

    @property
    def config_id(self) -> str:
        return (
            f"{self.model_id}|s{self.half_spread_bps:g}|q{self.gate_quantile:g}"
            f"|v{self.vol_widen_bps:g}|i{self.inventory_skew_bps:g}"
        )


def make_folds(index: pd.DatetimeIndex, warmup_hours: float, block_hours: float) -> list[Fold]:
    """Expanding train / adjacent test folds with one purged target row."""
    if not index.is_monotonic_increasing:
        raise ValueError("Panel index must be chronological")
    warmup_end = index[0] + pd.Timedelta(hours=warmup_hours)
    block = pd.Timedelta(hours=block_hours)
    folds: list[Fold] = []
    start = warmup_end
    fold_id = 0
    while start < index[-1]:
        end = start + block
        test_start = int(index.searchsorted(start, side="left"))
        test_end = len(index) if end > index[-1] else int(index.searchsorted(end, side="left"))
        train_end = test_start - 1  # index train_end is purged; target reaches test_start
        if train_end >= 200 and test_end - test_start >= 100:
            folds.append(Fold(fold_id, train_end, test_start, test_end, index[test_start], index[test_end - 1]))
            fold_id += 1
        start = end
    if len(folds) < 5:
        raise ValueError(f"Need at least five walk-forward folds, got {len(folds)}")
    return folds


def build_model(name: str):
    if name == "ridge":
        return make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            RidgeCV(alphas=np.logspace(-4, 4, 17), cv=TimeSeriesSplit(3, gap=1)),
        )
    if name == "hist_gb":
        return make_pipeline(
            SimpleImputer(strategy="median"),
            HistGradientBoostingRegressor(
                max_depth=3,
                max_iter=150,
                learning_rate=0.04,
                l2_regularization=1.0,
                random_state=7,
            ),
        )
    raise ValueError(f"Unknown model {name!r}")


def safe_corr(left: np.ndarray, right: np.ndarray) -> float:
    finite = np.isfinite(left) & np.isfinite(right)
    if finite.sum() < 20 or np.std(left[finite]) == 0 or np.std(right[finite]) == 0:
        return float("nan")
    return float(np.corrcoef(left[finite], right[finite])[0, 1])


def walk_forward_predictions(
    panel: pd.DataFrame, folds: list[Fold]
) -> tuple[dict[tuple[int, str], pd.DataFrame], pd.DataFrame]:
    """Fit return and absolute-return models using only rows before each fold."""
    predictions: dict[tuple[int, str], pd.DataFrame] = {}
    metrics: list[dict[str, Any]] = []
    y_return = panel["target_return_1"].to_numpy(float)
    y_abs = panel["target_abs_1"].to_numpy(float)
    for fold in folds:
        train_pos = np.arange(fold.train_end)
        test_pos = np.arange(fold.test_start, fold.test_end)
        for feature_set, names in FEATURE_SETS.items():
            available = [name for name in names if name in panel]
            X_train = panel.iloc[train_pos][available]
            X_test = panel.iloc[test_pos][available]
            valid_train = np.isfinite(y_return[train_pos]) & np.isfinite(y_abs[train_pos])
            valid_test = np.isfinite(y_return[test_pos]) & np.isfinite(y_abs[test_pos])
            if valid_train.sum() < 200 or valid_test.sum() < 100:
                continue
            for model_name in MODEL_NAMES:
                model_id = f"{model_name}_{feature_set}"
                direction_model = build_model(model_name).fit(X_train.iloc[valid_train], y_return[train_pos][valid_train])
                risk_model = build_model(model_name).fit(X_train.iloc[valid_train], y_abs[train_pos][valid_train])
                pred_return = direction_model.predict(X_test)
                pred_abs = np.maximum(risk_model.predict(X_test), 0.0)
                train_pred_return = direction_model.predict(X_train.iloc[valid_train])
                train_pred_abs = np.maximum(risk_model.predict(X_train.iloc[valid_train]), 0.0)
                frame = panel.iloc[test_pos][["open", "high", "low", "close"]].copy()
                frame["next_high"] = panel["high"].shift(-1).iloc[test_pos].to_numpy(float)
                frame["next_low"] = panel["low"].shift(-1).iloc[test_pos].to_numpy(float)
                frame["next_close"] = panel["close"].shift(-1).iloc[test_pos].to_numpy(float)
                frame["pred_return"] = pred_return
                frame["pred_abs"] = pred_abs
                for quantile in (0.5, 0.75, 0.9):
                    frame[f"direction_q{int(quantile * 100)}"] = np.quantile(np.abs(train_pred_return), quantile)
                frame["risk_median"] = np.median(train_pred_abs)
                frame["risk_iqr"] = max(
                    np.quantile(train_pred_abs, 0.75) - np.quantile(train_pred_abs, 0.25),
                    np.finfo(float).eps,
                )
                frame = frame.iloc[np.flatnonzero(valid_test)].copy()
                predictions[(fold.fold, model_id)] = frame
                direction_metrics = mm.regression_metrics(y_return[test_pos][valid_test], pred_return[valid_test])
                metrics.append(
                    {
                        "fold": fold.fold,
                        "start": fold.start,
                        "end": fold.end,
                        "model_id": model_id,
                        "model": model_name,
                        "feature_set": feature_set,
                        **{f"model_{key}": value for key, value in direction_metrics.items()},
                        "abs_corr": safe_corr(y_abs[test_pos][valid_test], pred_abs[valid_test]),
                        "abs_mae_bps": float(np.mean(np.abs(y_abs[test_pos][valid_test] - pred_abs[valid_test])) * 1e4),
                    }
                )
    return predictions, pd.DataFrame(metrics)


def _simulate_maker(
    frame: pd.DataFrame,
    config: StrategyConfig,
    maker_fee_bps: float,
    liquidation_bps: float,
    order_qty: float,
    max_inventory: float,
) -> tuple[dict[str, float | int], pd.DataFrame]:
    required = {
        "close",
        "next_high",
        "next_low",
        "next_close",
        "pred_return",
        "pred_abs",
        "risk_median",
        "risk_iqr",
    }
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing simulator columns: {sorted(missing)}")
    inventory = cash = fees = filled_notional = 0.0
    max_abs_inventory_seen = 0.0
    fills = touched = 0
    half_spreads: list[float] = []
    events: list[dict[str, Any]] = []
    threshold_column = f"direction_q{int(config.gate_quantile * 100)}"
    arrays = {name: frame[name].to_numpy(float) for name in required}
    threshold = (
        frame[threshold_column].to_numpy(float)
        if config.gate_quantile > 0
        else np.full(len(frame), np.inf)
    )
    for i in range(len(frame)):
        mid = arrays["close"][i]
        next_mid = arrays["next_close"][i]
        if not np.isfinite(
            [mid, next_mid, arrays["next_high"][i], arrays["next_low"][i]]
        ).all():
            continue
        risk_z = max(
            0.0,
            (arrays["pred_abs"][i] - arrays["risk_median"][i])
            / arrays["risk_iqr"][i],
        )
        half_spread = (
            config.half_spread_bps
            + config.vol_widen_bps * min(risk_z, 4.0)
        )
        center_shift = -config.inventory_skew_bps * inventory / max_inventory
        center = mid * (1.0 + center_shift * 1e-4)
        bid = center * (1.0 - half_spread * 1e-4)
        ask = center * (1.0 + half_spread * 1e-4)
        allow_bid = not (arrays["pred_return"][i] < -threshold[i])
        allow_ask = not (arrays["pred_return"][i] > threshold[i])
        bid_touch = (
            allow_bid
            and arrays["next_low"][i] <= bid
            and inventory + order_qty <= max_inventory + 1e-12
        )
        ask_touch = (
            allow_ask
            and arrays["next_high"][i] >= ask
            and inventory - order_qty >= -max_inventory - 1e-12
        )
        if bid_touch or ask_touch:
            touched += 1
        side = 0
        if bid_touch and ask_touch:
            bid_markout = (next_mid / bid - 1.0) * 1e4 - maker_fee_bps
            ask_markout = (ask / next_mid - 1.0) * 1e4 - maker_fee_bps
            side = 1 if bid_markout <= ask_markout else -1
        elif bid_touch:
            side = 1
        elif ask_touch:
            side = -1
        fill_price = float("nan")
        if side:
            fill_price = bid if side > 0 else ask
            notional = order_qty * fill_price
            fee = notional * maker_fee_bps * 1e-4
            inventory += side * order_qty
            max_abs_inventory_seen = max(max_abs_inventory_seen, abs(inventory))
            cash -= side * notional + fee
            fees += fee
            filled_notional += notional
            fills += 1
        equity = cash + inventory * next_mid
        half_spreads.append(half_spread)
        events.append(
            {
                "timestamp": frame.index[i],
                "mid": mid,
                "next_high": arrays["next_high"][i],
                "next_low": arrays["next_low"][i],
                "next_close": next_mid,
                "bid": bid,
                "ask": ask,
                "half_spread_bps": half_spread,
                "center_shift_bps": center_shift,
                "pred_return": arrays["pred_return"][i],
                "pred_abs": arrays["pred_abs"][i],
                "risk_z": risk_z,
                "direction_threshold": threshold[i],
                "allow_bid": allow_bid,
                "allow_ask": allow_ask,
                "bid_touch": bid_touch,
                "ask_touch": ask_touch,
                "fill_side": side,
                "fill_price": fill_price,
                "inventory": inventory,
                "cash": cash,
                "equity": equity,
                "cumulative_fees": fees,
            }
        )
    terminal_mid = float(frame["next_close"].dropna().iloc[-1])
    terminal_inventory = inventory
    liquidation_cost = abs(inventory) * terminal_mid * liquidation_bps * 1e-4
    cash += inventory * terminal_mid - liquidation_cost
    path = pd.DataFrame(events)
    if not path.empty:
        path.loc[path.index[-1], "equity"] = cash
        path["terminal_liquidation"] = False
        path.loc[path.index[-1], "terminal_liquidation"] = True
        path = path.set_index("timestamp")
    equity = np.r_[0.0, path["equity"].to_numpy(float)]
    drawdown = np.maximum.accumulate(equity) - equity
    edge_bps = cash / filled_notional * 1e4 if filled_notional else float("nan")
    drawdown_bps = (
        float(np.max(drawdown)) / filled_notional * 1e4
        if filled_notional
        else float("nan")
    )
    metrics: dict[str, float | int] = {
        "pnl_usd": cash,
        "fills": fills,
        "filled_notional_usd": filled_notional,
        "edge_bps": edge_bps,
        "max_drawdown_usd": float(np.max(drawdown)),
        "drawdown_bps": drawdown_bps,
        "touch_rate": touched / len(frame) if len(frame) else float("nan"),
        "maker_fees_usd": fees,
        "mean_half_spread_bps": (
            float(np.mean(half_spreads)) if half_spreads else float("nan")
        ),
        "max_abs_inventory_btc": max_abs_inventory_seen,
        "terminal_inventory_btc": terminal_inventory,
        "liquidation_cost_usd": liquidation_cost,
    }
    return metrics, path


def simulate_maker(
    frame: pd.DataFrame,
    config: StrategyConfig,
    maker_fee_bps: float = 2.0,
    liquidation_bps: float = 7.0,
    order_qty: float = 0.001,
    max_inventory: float = 0.01,
) -> dict[str, float | int]:
    """Conservative one-bar touch-fill simulation with inventory accounting.

    Quotes use information available at the current bar close. Touches use only
    the subsequent bar. If both quotes touch, the feasible side with the worse
    next-close markout fills; this avoids assuming favorable intrabar ordering.
    """
    metrics, _ = _simulate_maker(
        frame,
        config,
        maker_fee_bps,
        liquidation_bps,
        order_qty,
        max_inventory,
    )
    return metrics


def simulate_maker_path(
    frame: pd.DataFrame,
    config: StrategyConfig,
    maker_fee_bps: float = 2.0,
    liquidation_bps: float = 7.0,
    order_qty: float = 0.001,
    max_inventory: float = 0.01,
) -> tuple[dict[str, float | int], pd.DataFrame]:
    """Return simulator metrics plus the causal quote/fill/inventory event path."""
    return _simulate_maker(
        frame,
        config,
        maker_fee_bps,
        liquidation_bps,
        order_qty,
        max_inventory,
    )


def strategy_grid(model_ids: list[str]) -> list[StrategyConfig]:
    return [
        StrategyConfig(model_id, spread, gate, widen, skew)
        for model_id, spread, gate, widen, skew in product(
            model_ids, (3.0, 5.0, 8.0, 12.0), (0.0, 0.5, 0.75, 0.9), (0.0, 2.0), (0.0, 2.0)
        )
    ]


def run_strategies(
    predictions: dict[tuple[int, str], pd.DataFrame],
    model_metrics: pd.DataFrame,
    configs: list[StrategyConfig],
    args: argparse.Namespace,
) -> pd.DataFrame:
    metric_index = model_metrics.set_index(["fold", "model_id"])
    rows: list[dict[str, Any]] = []
    folds = sorted({key[0] for key in predictions})
    for fold in folds:
        for config in configs:
            frame = predictions.get((fold, config.model_id))
            if frame is None:
                continue
            simulation = simulate_maker(
                frame,
                config,
                maker_fee_bps=args.maker_fee_bps,
                liquidation_bps=args.liquidation_bps,
                order_qty=args.order_qty,
                max_inventory=args.max_inventory,
            )
            model_row = metric_index.loc[(fold, config.model_id)]
            utility = simulation["edge_bps"] - 0.25 * simulation["drawdown_bps"] if simulation["fills"] else -100.0
            rows.append(
                {
                    "fold": fold,
                    "config_id": config.config_id,
                    **asdict(config),
                    **simulation,
                    "utility": utility,
                    **{name: model_row[name] for name in model_row.index if name.startswith("model_") or name.startswith("abs_")},
                }
            )
    return pd.DataFrame(rows)


def historical_features(results: pd.DataFrame, before_fold: int) -> pd.DataFrame:
    history = results[results["fold"] < before_fold]
    grouped = history.groupby("config_id", as_index=False).agg(
        model_corr=("model_corr", "mean"),
        model_auc=("model_auc", "mean"),
        model_r2_zero=("model_r2_zero", "mean"),
        model_break_even_cost_bps=("model_break_even_cost_bps", "mean"),
        abs_corr=("abs_corr", "mean"),
        abs_mae_bps=("abs_mae_bps", "mean"),
        trailing_edge_bps=("edge_bps", "mean"),
        trailing_mean_utility=("utility", "mean"),
        trailing_drawdown_bps=("drawdown_bps", "mean"),
        trailing_fills=("fills", "mean"),
        profitable_fold_rate=("pnl_usd", lambda values: float(np.mean(np.asarray(values) > 0))),
    )
    params = history.sort_values("fold").drop_duplicates("config_id", keep="last")[[
        "config_id", "half_spread_bps", "gate_quantile", "vol_widen_bps", "inventory_skew_bps"
    ]]
    return grouped.merge(params, on="config_id", how="left")


def selector_samples(results: pd.DataFrame, before_fold: int) -> pd.DataFrame:
    samples: list[pd.DataFrame] = []
    for target_fold in range(2, before_fold):
        features = historical_features(results, target_fold)
        target = results[results["fold"] == target_fold][["config_id", "utility"]]
        sample = features.merge(target, on="config_id", how="inner")
        sample["target_fold"] = target_fold
        samples.append(sample)
    return pd.concat(samples, ignore_index=True) if samples else pd.DataFrame()


def run_selector(results: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Prequential direct and metric-aware selection; current-fold results are unseen."""
    selections: list[dict[str, Any]] = []
    importance_rows: list[dict[str, Any]] = []
    for fold in sorted(results["fold"].unique()):
        if fold < 4:
            continue
        current_features = historical_features(results, fold)
        eligible = current_features[(current_features["trailing_fills"] >= 10) & np.isfinite(current_features["trailing_edge_bps"])].copy()
        if eligible.empty:
            continue
        direct_id = eligible.sort_values(["trailing_edge_bps", "profitable_fold_rate"], ascending=False).iloc[0]["config_id"]
        robust = eligible[eligible["profitable_fold_rate"] >= 0.4]
        robust_id = (
            robust.sort_values(["trailing_mean_utility", "profitable_fold_rate"], ascending=False).iloc[0]["config_id"]
            if not robust.empty
            else direct_id
        )
        samples = selector_samples(results, fold)
        if len(samples) >= 100:
            meta = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=10.0))
            meta.fit(samples[list(METRIC_FEATURES)], samples["utility"])
            eligible["selector_score"] = meta.predict(eligible[list(METRIC_FEATURES)])
            meta_id = eligible.nlargest(1, "selector_score").iloc[0]["config_id"]
            coefficients = meta[-1].coef_
            for name, coefficient in zip(METRIC_FEATURES, coefficients, strict=True):
                importance_rows.append({"fold": fold, "metric": name, "coefficient": coefficient, "abs_coefficient": abs(coefficient)})
        else:
            meta_id = direct_id
        for selector, config_id in (
            ("trailing_edge", direct_id),
            ("robust_utility", robust_id),
            ("metric_ridge", meta_id),
        ):
            realized = results[(results["fold"] == fold) & results["config_id"].eq(config_id)].iloc[0]
            selections.append({"selector": selector, **realized.to_dict()})
    return pd.DataFrame(selections), pd.DataFrame(importance_rows)


def summarize_candidates(results: pd.DataFrame) -> pd.DataFrame:
    summary = results.groupby("config_id", as_index=False).agg(
        model_id=("model_id", "first"),
        half_spread_bps=("half_spread_bps", "first"),
        gate_quantile=("gate_quantile", "first"),
        vol_widen_bps=("vol_widen_bps", "first"),
        inventory_skew_bps=("inventory_skew_bps", "first"),
        folds=("fold", "nunique"),
        total_pnl_usd=("pnl_usd", "sum"),
        total_fills=("fills", "sum"),
        mean_edge_bps=("edge_bps", "mean"),
        median_edge_bps=("edge_bps", "median"),
        mean_drawdown_bps=("drawdown_bps", "mean"),
        profitable_fold_rate=("pnl_usd", lambda values: float(np.mean(np.asarray(values) > 0))),
    )
    summary["research_candidate"] = (
        (summary["total_pnl_usd"] > 0)
        & (summary["total_fills"] >= 100)
        & (summary["median_edge_bps"] > 0)
        & (summary["profitable_fold_rate"] >= 0.6)
    )
    return summary.sort_values(["research_candidate", "mean_edge_bps"], ascending=False)


def plot_results(
    candidates: pd.DataFrame, selections: pd.DataFrame, importance: pd.DataFrame, output_dir: Path
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].scatter(candidates["total_fills"], candidates["mean_edge_bps"], c=candidates["half_spread_bps"], cmap="viridis", alpha=0.5)
    axes[0].axhline(0, color="black", linewidth=1)
    axes[0].set_xlabel("total conservative fills")
    axes[0].set_ylabel("mean fold edge (bp)")
    axes[0].set_title("Strategy frontier; color = base half-spread")
    for selector, group in selections.groupby("selector"):
        ordered = group.sort_values("fold")
        axes[1].plot(ordered["fold"], ordered["pnl_usd"].cumsum(), marker="o", label=selector)
    axes[1].axhline(0, color="black", linewidth=1)
    axes[1].set_title("Prequential selector cumulative P&L")
    axes[1].set_xlabel("unseen evaluation fold")
    axes[1].set_ylabel("USD")
    axes[1].legend()
    plt.tight_layout()
    fig.savefig(output_dir / "strategy_frontier_and_selector.png", dpi=160)
    plt.close(fig)
    if not importance.empty:
        ranked = importance.groupby("metric")["abs_coefficient"].mean().sort_values()
        fig, ax = plt.subplots(figsize=(9, 6))
        ranked.plot.barh(ax=ax)
        ax.set_title("Metric-selector standardized coefficient magnitude")
        ax.set_xlabel("mean absolute coefficient")
        plt.tight_layout()
        fig.savefig(output_dir / "selector_metric_importance.png", dpi=160)
        plt.close(fig)


def run(args: argparse.Namespace) -> None:
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    trades, trade_path = mm.load_trades(REPO / "data")
    depth = mm.load_depth(REPO / "data")
    depth_features = mm.depth_feature_frame(depth)
    all_model_metrics: list[pd.DataFrame] = []
    all_strategy_results: list[pd.DataFrame] = []
    fold_manifest: list[dict[str, Any]] = []
    for timeframe in args.timeframes:
        seconds = mm.TIMEFRAMES[timeframe]
        panel = mm.build_panel(trades, depth_features, timeframe, seconds)
        folds = make_folds(panel.index, args.warmup_hours, args.block_hours)
        predictions, model_metrics = walk_forward_predictions(panel, folds)
        model_ids = sorted(model_metrics["model_id"].unique())
        results = run_strategies(predictions, model_metrics, strategy_grid(model_ids), args)
        model_metrics.insert(0, "timeframe", timeframe)
        results.insert(0, "timeframe", timeframe)
        all_model_metrics.append(model_metrics)
        all_strategy_results.append(results)
        fold_manifest.extend({"timeframe": timeframe, **asdict(fold)} for fold in folds)
        print(f"{timeframe}: {len(panel):,} bars, {len(folds)} folds, {len(results):,} candidate-folds")
    model_metrics = pd.concat(all_model_metrics, ignore_index=True)
    strategy_results = pd.concat(all_strategy_results, ignore_index=True)
    selector_parts = []
    importance_parts = []
    candidate_parts = []
    for timeframe, frame in strategy_results.groupby("timeframe"):
        selections, importance = run_selector(frame)
        importance.insert(0, "timeframe", timeframe)
        candidates = summarize_candidates(frame)
        candidates.insert(0, "timeframe", timeframe)
        selector_parts.append(selections)
        importance_parts.append(importance)
        candidate_parts.append(candidates)
    selections = pd.concat(selector_parts, ignore_index=True)
    importance = pd.concat(importance_parts, ignore_index=True)
    candidates = pd.concat(candidate_parts, ignore_index=True)
    metric_diagnostics = importance.groupby(["timeframe", "metric"], as_index=False).agg(
        mean_abs_coefficient=("abs_coefficient", "mean"),
        mean_signed_coefficient=("coefficient", "mean"),
        sign_consistency=("coefficient", lambda values: abs(float(np.mean(np.sign(values))))),
    ).sort_values(["timeframe", "mean_abs_coefficient"], ascending=[True, False])
    model_metrics.to_csv(output_dir / "walk_forward_model_metrics.csv", index=False)
    strategy_results.to_csv(output_dir / "strategy_fold_results.csv", index=False)
    selections.to_csv(output_dir / "prequential_selector_results.csv", index=False)
    importance.to_csv(output_dir / "selector_metric_importance.csv", index=False)
    metric_diagnostics.to_csv(output_dir / "selector_metric_diagnostics.csv", index=False)
    candidates.to_csv(output_dir / "strategy_candidates.csv", index=False)
    pd.DataFrame(fold_manifest).to_csv(output_dir / "fold_manifest.csv", index=False)
    plot_results(candidates, selections, importance, output_dir)
    selector_summary = selections.groupby(["timeframe", "selector"], as_index=False).agg(
        folds=("fold", "count"), total_pnl_usd=("pnl_usd", "sum"), total_fills=("fills", "sum"),
        mean_edge_bps=("edge_bps", "mean"), profitable_fold_rate=("pnl_usd", lambda x: float(np.mean(np.asarray(x) > 0))),
        max_drawdown_usd=("max_drawdown_usd", "max"),
    )
    selector_summary["promising"] = (
        (selector_summary["total_pnl_usd"] > 0)
        & (selector_summary["total_fills"] >= 50)
        & (selector_summary["profitable_fold_rate"] >= 0.6)
    )
    selector_summary["research_candidate"] = (
        selector_summary["promising"] & (selector_summary["total_fills"] >= 100)
    )
    summary = {
        "trade_cache": trade_path.name,
        "timeframes": args.timeframes,
        "folds": len(fold_manifest),
        "candidate_fold_results": len(strategy_results),
        "research_candidates": int(candidates["research_candidate"].sum()),
        "promising_selectors": int(selector_summary["promising"].sum()),
        "selector_research_candidates": int(selector_summary["research_candidate"].sum()),
        "selector_summary": selector_summary.to_dict(orient="records"),
        "top_candidates": candidates.head(20).to_dict(orient="records"),
        "metric_importance": importance.groupby("metric")["abs_coefficient"].mean().sort_values(ascending=False).to_dict(),
        "metric_diagnostics": metric_diagnostics.to_dict(orient="records"),
        "limitations": [
            "Two aggregate-trade days only; candidates are not independently validated.",
            "Touch fills omit queue position, latency, cancellations, partial fills, and true BBO.",
            "Same-bar dual touches are resolved adversarially and each fold ends with costly liquidation.",
            "Grid search multiplicity remains; prequential selector results are the primary viability check.",
        ],
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    print(selector_summary.to_string(index=False))
    print(f"research candidates: {summary['research_candidates']}; artifacts: {output_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="artifacts/strategy_selector")
    parser.add_argument("--timeframes", nargs="+", choices=tuple(mm.TIMEFRAMES), default=["5s", "30s"])
    parser.add_argument("--warmup-hours", type=float, default=12.0)
    parser.add_argument("--block-hours", type=float, default=3.0)
    parser.add_argument("--maker-fee-bps", type=float, default=2.0)
    parser.add_argument("--liquidation-bps", type=float, default=7.0)
    parser.add_argument("--order-qty", type=float, default=0.001)
    parser.add_argument("--max-inventory", type=float, default=0.01)
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args())
