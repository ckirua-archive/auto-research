"""Smoke tests for Batch 1 measures / panel / eval (numpy-first).

Run from repo root::

    PYTHONPATH=lab/vol-forecast .venv/bin/python -m unittest \\
        lab.vol-forecast.tests.test_measures_smoke

or::

    cd lab/vol-forecast && PYTHONPATH=. ../../.venv/bin/python -m unittest tests.test_measures_smoke
"""

from __future__ import annotations

import ast
import sys
import unittest
from pathlib import Path

import numpy as np


def _top_level_pandas_imports(src: str) -> list[str]:
    """Return top-level ``pandas`` import names (ignore function-local helpers)."""
    tree = ast.parse(src)
    hits: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "pandas" or alias.name.startswith("pandas."):
                    hits.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module and (
                node.module == "pandas" or node.module.startswith("pandas.")
            ):
                hits.append(node.module)
    return hits

# Package root for ``import vf`` when tests are discovered without PYTHONPATH.
_LAB = Path(__file__).resolve().parents[1]
if str(_LAB) not in sys.path:
    sys.path.insert(0, str(_LAB))

_REPO = Path(__file__).resolve().parents[3]
_CACHE_DIRS: tuple[Path, ...] = (
    _REPO / "papers" / "vol-forecast" / "data",
    _REPO / "data",
)


def _synthetic_gbm_logp(
    n: int = 17_280,
    *,
    seed: int = 0,
    s0: float = 100.0,
    sigma: float = 0.02,
    dt: float = 5.0 / 86_400.0,
) -> np.ndarray:
    """One UTC-day of 5s GBM log-prices (``n=17280``)."""
    rng = np.random.default_rng(seed)
    dW = rng.normal(0.0, np.sqrt(dt), size=n - 1)
    incr = -0.5 * sigma**2 * dt + sigma * dW
    return np.log(s0) + np.concatenate([[0.0], np.cumsum(incr)])


def _find_btc_trades_cache() -> Path | None:
    """Prefer existing BTCUSDT trades parquet; no downloads."""
    candidates: list[Path] = []
    for d in _CACHE_DIRS:
        if not d.is_dir():
            continue
        candidates.extend(sorted(d.glob("BTCUSDT_trades_*.parquet")))
    return candidates[0] if candidates else None


class TestCoreImportNoPandas(unittest.TestCase):
    def test_public_imports_without_pandas(self) -> None:
        from vf import daily_measure_panel, medrv, qlike, rv, tsrv

        for name, obj in (
            ("rv", rv),
            ("tsrv", tsrv),
            ("medrv", medrv),
            ("daily_measure_panel", daily_measure_panel),
            ("qlike", qlike),
        ):
            self.assertTrue(callable(obj), msg=name)

        # Core math modules: no top-level pandas (lazy helpers inside functions OK).
        import vf.eval as eval_mod
        import vf.kernels as kernels_mod
        import vf.measures as measures_mod
        import vf.panel as panel_mod

        for mod in (measures_mod, kernels_mod, eval_mod, panel_mod):
            src = Path(mod.__file__).read_text(encoding="utf-8")
            hits = _top_level_pandas_imports(src)
            self.assertEqual(
                hits,
                [],
                msg=f"{mod.__name__} must not import pandas at module top level",
            )

    def test_package_import_does_not_load_pandas(self) -> None:
        """Fresh interpreter: ``import vf`` must not require pandas."""
        import subprocess

        script = (
            "import sys\n"
            f"sys.path.insert(0, {str(_LAB)!r})\n"
            "assert 'pandas' not in sys.modules\n"
            "from vf import rv, tsrv, medrv, daily_measure_panel, qlike\n"
            "assert 'pandas' not in sys.modules, sorted(sys.modules)\n"
            "print('ok')\n"
        )
        py = _REPO / ".venv" / "bin" / "python"
        exe = str(py) if py.is_file() else sys.executable
        proc = subprocess.run(
            [exe, "-c", script],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            proc.returncode,
            0,
            msg=f"stdout={proc.stdout!r} stderr={proc.stderr!r}",
        )


class TestSyntheticMeasures(unittest.TestCase):
    def setUp(self) -> None:
        self.logp = _synthetic_gbm_logp()
        self.kn5 = 60  # 5 min on 5s grid
        self.times = np.datetime64("2026-07-22T00:00:00") + np.arange(
            self.logp.size
        ) * np.timedelta64(5, "s")

    def test_rv_family_finite_positive(self) -> None:
        from vf import bpv, medrv, realized_kernel_parzen, rv, rv_subsampled, trv, tsrv

        for name, val in (
            ("rv", rv(self.logp, self.kn5)),
            ("rv_subsampled", rv_subsampled(self.logp, self.kn5)),
            ("tsrv", tsrv(self.logp, self.kn5)),
            ("medrv", medrv(self.logp, self.kn5)),
            ("bpv", bpv(self.logp, self.kn5)),
            ("trv", trv(self.logp, self.kn5)),
            ("rk", realized_kernel_parzen(self.logp, H=40)),
        ):
            self.assertTrue(np.isfinite(val), msg=name)
            self.assertGreater(val, 0.0, msg=name)

    def test_qlike_identity(self) -> None:
        from vf import qlike

        self.assertAlmostEqual(qlike(0.001, 0.001), 0.0, places=12)
        loss = qlike(np.array([0.001, 0.002]), np.array([0.0012, 0.0021]))
        self.assertTrue(np.isfinite(loss))
        self.assertGreater(loss, 0.0)

    def test_daily_measure_panel_one_day(self) -> None:
        from vf import daily_measure_panel

        panel = daily_measure_panel(
            self.logp,
            self.times,
            freqs_min=(5,),
            grid_seconds=5.0,
            min_bars=100,
            rk_H=40,
        )
        self.assertEqual(panel["date"].shape, (1,))
        self.assertIn("RV_5", panel)
        self.assertIn("MedRV_5", panel)
        self.assertIn("TSRV_5", panel)
        self.assertIn("RK", panel)
        self.assertTrue(np.isfinite(panel["RV_5"][0]))
        self.assertGreater(panel["RV_5"][0], 0.0)


@unittest.skipUnless(_find_btc_trades_cache() is not None, "no BTCUSDT trades cache")
class TestCachedDayOptional(unittest.TestCase):
    def test_one_cached_btc_day(self) -> None:
        import pandas as pd

        from vf import daily_measure_panel, log_prices, rv
        from vf.bars import minutes_to_kn, ticks_to_last_price

        path = _find_btc_trades_cache()
        assert path is not None
        raw = pd.read_parquet(path)
        grid = ticks_to_last_price(raw, freq="5s")
        y = log_prices(grid)
        self.assertGreaterEqual(y.size, 1000)

        gs = 5.0
        kn = minutes_to_kn(5, gs)
        r = rv(y, kn)
        self.assertTrue(np.isfinite(r))
        self.assertGreater(r, 0.0)

        panel = daily_measure_panel(
            y,
            grid.times,
            freqs_min=(5,),
            grid_seconds=gs,
            min_bars=1000,
            rk_H=40,
        )
        self.assertGreaterEqual(panel["date"].size, 1)
        self.assertTrue(np.isfinite(panel["RV_5"][0]))


if __name__ == "__main__":
    unittest.main()
