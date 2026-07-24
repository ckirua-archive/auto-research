"""Contract tests for forecast features, models, and expanding OOS evaluation."""

from __future__ import annotations

import unittest

import numpy as np

from vf import (
    ar_design,
    ar_model_factory,
    expanding_oos,
    har_design,
    har_model_factory,
    krr_model_factory,
    ridge_model_factory,
)


class TestForecastPipeline(unittest.TestCase):
    def test_har_design_aligns_lags_target_and_dates(self) -> None:
        rv = np.arange(1.0, 6.0)
        dates = np.arange("2026-01-01", "2026-01-06", dtype="datetime64[D]")

        X, y, index = har_design(rv, dates, week=2, month=3)

        np.testing.assert_allclose(X, [[3.0, 2.5, 2.0], [4.0, 3.5, 3.0]])
        np.testing.assert_allclose(y, [4.0, 5.0])
        np.testing.assert_array_equal(index, dates[2:4].astype("datetime64[ns]"))

    def test_public_models_run_chronological_oos(self) -> None:
        rv = np.arange(1.0, 41.0)
        X_har, y_har, index_har = har_design(rv, week=2, month=3)
        X_ar, y_ar, index_ar = ar_design(rv)
        common, har_pos, ar_pos = np.intersect1d(
            index_har, index_ar, return_indices=True
        )
        self.assertEqual(len(common), 37)
        np.testing.assert_allclose(y_har[har_pos], y_ar[ar_pos])

        cases = (
            (X_har[har_pos], har_model_factory),
            (X_ar[ar_pos], ar_model_factory),
            (X_har[har_pos], ridge_model_factory),
            (X_har[har_pos], krr_model_factory),
        )
        for X, factory in cases:
            with self.subTest(factory=factory.__name__):
                result = expanding_oos(y_har[har_pos], X, factory, min_train=20)
                self.assertEqual(int(result["n_oos"][0]), 17)
                self.assertTrue(np.all(np.isfinite(result["y_hat"][20:])))
                self.assertTrue(np.isfinite(result["mse"][0]))
                self.assertTrue(np.isfinite(result["qlike"][0]))


if __name__ == "__main__":
    unittest.main()
