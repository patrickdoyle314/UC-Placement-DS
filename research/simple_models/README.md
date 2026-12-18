# Simple share models vs naive (2026-12-10)

Backtest of simple, explainable state-level share forecasts against last year's shares (naive),
with the same protocol as `src/share_baseline.py` (held-out FY2018–FY2025, EPS = 1e-4 floor,
log score per release, winner rule AS-20).

Models tried: lazy Markov chain, graph diffusion on state borders, momentum, depth-2 tree,
random forest. **All fail AS-20 vs naive** (best 2–3 of 8 year wins). The hindsight ceiling of
these ideas is about 0.0001 per child, against an oracle gap of 0.004–0.02. Recommendation:
keep the fallback (naive shares + moment-fitted Dirichlet noise), which can be explained as a
Pólya urn with κ balls coloured by last year's shares.

Run (needs scikit-learn):
`python research/simple_models/simple_models.py results/state_ranks.csv research/simple_models/bt.csv`
prints the per-model summary and writes the per-year backtest to `bt.csv`
(fy, method, releases, log_score, mae_pts), which is committed here.
