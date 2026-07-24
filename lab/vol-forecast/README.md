# Vol-forecast lab

Small reusable Python package for realized-vol measures, features, models, and eval on BTCUSDT empirics. Paper notebooks under `papers/vol-forecast/` stay provenance; this folder owns shared math and conclusion memos.

**Numpy-first:** core estimators and eval use `numpy` only. Pandas is reserved for Vision DataFrame boundaries and optional notebook helpers (`panel_to_frame`, `price_grid_to_series`, …).

**Start here**

- [00_research_map.md](00_research_map.md) — reading map, taxonomy, crypto caveats
- [API_CONTRACT.md](API_CONTRACT.md) — frozen public API for `vf` (Batch 1+ agents)
- [BINANCE_VISION_USDM.md](BINANCE_VISION_USDM.md) — USD-M historical data sources, archive layouts, and cache conventions
- [`nbs/`](nbs/) — executed measure, forecast-model, and volatility-strategy research notebooks
- [`experiments/mm_information.py`](experiments/mm_information.py) — non-notebook causal information, model, and quote-toxicity research harness
- [`experiments/04_information_relevance_dashboard.ipynb`](experiments/04_information_relevance_dashboard.ipynb) — executed MI, stability, model, and quote-toxicity dashboard
- [`experiments/05_shap_feature_selection.ipynb`](experiments/05_shap_feature_selection.ipynb) — fold-local SHAP selection with block-null controls and sealed Day-2 comparison
- [`experiments/strategy_selector.py`](experiments/strategy_selector.py) — walk-forward return/risk models, conservative maker simulation, strategy grid, and prequential metric selector
- [`experiments/06_strategy_selector_lab.ipynb`](experiments/06_strategy_selector_lab.ipynb) — executed simulator contract, model diagnostics, strategy frontier, selector race, and viability decision
- [`experiments/07_strategy_simulator_walkthrough.ipynb`](experiments/07_strategy_simulator_walkthrough.ipynb) — real unseen-fold quotes, gates, touches, fills, inventory, equity, and strategy comparison

**Package**

```text
vf/          # import with PYTHONPATH=lab/vol-forecast
tests/       # smoke tests (added by Batch 1 integrator)
nbs/         # reproducible executed comparison and strategy notebooks
experiments/ # reproducible command-line research harnesses
artifacts/   # generated CSV, JSON, and plot outputs
```

Phase 1 target: next UTC-day QV proxy via lead robust consensus; prefer Vision `trades` → 5s last price (fallback `aggTrades`).
