"""Behavioral tests for the walk-forward maker simulator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

_LAB = Path(__file__).resolve().parents[1]
if str(_LAB / "experiments") not in sys.path:
    sys.path.insert(0, str(_LAB / "experiments"))

from strategy_selector import (
    StrategyConfig,
    make_folds,
    simulate_maker,
    simulate_maker_path,
)


class TestConservativeMakerSimulator(unittest.TestCase):
    def config(self, gate_quantile: float = 0.0) -> StrategyConfig:
        return StrategyConfig("test", 10.0, gate_quantile, 0.0, 0.0)

    def frame(self, *, next_high: float, next_low: float, next_close: float, prediction: float = 0.0) -> pd.DataFrame:
        index = pd.date_range("2026-07-24", periods=1, freq="5s", tz="UTC")
        return pd.DataFrame(
            {
                "close": [100.0],
                "next_high": [next_high],
                "next_low": [next_low],
                "next_close": [next_close],
                "pred_return": [prediction],
                "pred_abs": [0.0],
                "risk_median": [0.0],
                "risk_iqr": [1.0],
                "direction_q50": [0.01],
            },
            index=index,
        )

    def test_single_bid_fill_accounts_for_terminal_value(self) -> None:
        result = simulate_maker(
            self.frame(next_high=100.0, next_low=99.0, next_close=100.0),
            self.config(), maker_fee_bps=0.0, liquidation_bps=0.0,
            order_qty=1.0, max_inventory=1.0,
        )
        self.assertEqual(result["fills"], 1)
        self.assertAlmostEqual(result["pnl_usd"], 0.1, places=10)
        self.assertEqual(result["max_abs_inventory_btc"], 1.0)

    def test_detailed_path_reconciles_to_summary(self) -> None:
        result, path = simulate_maker_path(
            self.frame(next_high=100.0, next_low=99.0, next_close=100.0),
            self.config(), maker_fee_bps=0.0, liquidation_bps=0.0,
            order_qty=1.0, max_inventory=1.0,
        )
        self.assertEqual(len(path), 1)
        self.assertEqual(int(path["fill_side"].iloc[0]), 1)
        self.assertAlmostEqual(path["equity"].iloc[-1], result["pnl_usd"], places=10)
        self.assertTrue(bool(path["terminal_liquidation"].iloc[-1]))

    def test_dual_touch_selects_adverse_side(self) -> None:
        result = simulate_maker(
            self.frame(next_high=101.0, next_low=99.0, next_close=100.5),
            self.config(), maker_fee_bps=0.0, liquidation_bps=0.0,
            order_qty=1.0, max_inventory=1.0,
        )
        # Bid markout is favorable; ask markout is adverse, so the ask fills.
        self.assertEqual(result["fills"], 1)
        self.assertAlmostEqual(result["pnl_usd"], 100.1 - 100.5, places=10)

    def test_direction_gate_suppresses_predicted_toxic_ask(self) -> None:
        result = simulate_maker(
            self.frame(next_high=101.0, next_low=100.0, next_close=100.5, prediction=0.02),
            self.config(gate_quantile=0.5), maker_fee_bps=0.0,
            liquidation_bps=0.0, order_qty=1.0, max_inventory=1.0,
        )
        self.assertEqual(result["fills"], 0)
        self.assertEqual(result["pnl_usd"], 0.0)


class TestWalkForwardFolds(unittest.TestCase):
    def test_each_test_block_has_a_purged_predecessor(self) -> None:
        index = pd.date_range("2026-07-21", periods=24 * 60 * 2, freq="1min", tz="UTC")
        folds = make_folds(index, warmup_hours=6, block_hours=3)
        self.assertGreaterEqual(len(folds), 5)
        for fold in folds:
            self.assertEqual(fold.train_end, fold.test_start - 1)
            self.assertLess(fold.train_end, fold.test_start)
            self.assertLess(fold.test_start, fold.test_end)


if __name__ == "__main__":
    unittest.main()
