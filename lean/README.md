# Lean formalization of the math document

Lean 4 + Mathlib (v4.36.0) proofs of the claims in
`docs/math_methods_and_principles_2026-11-06.pdf` that are statements of mathematics.
Empirical claims (anything that depends on the data) are listed at the end and are
deliberately not formalized.

**Status: compiles** (2026-12-18, Lean 4.36.0, Mathlib v4.36.0): `lake build` succeeds with no `sorry`
and no added axioms. Build with:

```
cd lean
lake exe cache get   # prebuilt Mathlib
lake build
```

## Claim map

| Doc § | Claim | Lean |
|---|---|---|
| 1 | Expected releases N·π̂ sum to N; county figure = N·state share·county share | `Shares.expected_sum`, `Shares.county_expected_sum` |
| 2 | Shares p = y/Y sum to 1; listed county shares + other share = 1 | `Shares.shares_sum_one`, `Shares.county_shares_sum_one` |
| 3 | Log score is proper (Gibbs' inequality) | `LogScore.gibbs` |
| 3 | ...strictly: any forecast ≠ truth scores worse in expectation | `LogScore.gibbs_strict` |
| 3 | Even forecast scores log(1/n) whatever happens (log(1/51)) | `LogScore.even_forecast_score` |
| 3 | Realized LS = expected LS under observed shares | `LogScore.realized_eq_expected` |
| 6 | softmax gives positive shares summing to 1 | `Softmax.softmax_pos`, `softmax_sum_one` |
| 6 | Adding a constant to every α changes nothing | `Softmax.softmax_add_const` |
| 6 | Equal softmax ⇔ inputs differ by a constant | `Softmax.softmax_eq_iff_shift` |
| 6 | The zero-sum constraint picks exactly one α | `Softmax.exists_zero_sum_rep`, `zero_sum_rep_unique` |
| 6 | ρ = 1, α = 0 is the naive baseline | `Softmax.link_naive` |
| 6 | ρ = 0 is softmax(α), the same every year | `Softmax.link_rho_zero` |
| 6 | μ_s ∝ e^{α_s} p_s^ρ; weighted geometric mean reading | `Softmax.link_eq_rpow`, `link_geometric_mean` |
| 8 | P(≥ 6 of 8 wins by luck) = 37/256 ≈ 14.5% | `WinnerRule.winner_rule_luck`, `winner_rule_luck_approx` |
| 9 | Matched-category "other" makes categories sum to 1 | `Shares.matched_other_sum_one` |
| 10, 12 | Percentiles commute with x ↦ f·x (f > 0), and with any strictly increasing map | `Quantile.IsQuantile.mul_left`, `map_strictMono` |
| 12 | 0 ≤ f ≤ 1; f monotone in λ; λ ∈ [8/13, 1] gives f-range; 0.863 in range | `SchoolAge.*` |
| 12 | School-age ≤ releases, and the school-age range sits inside the release range | `SchoolAge.school_le_releases`, `Quantile.school_range` |
| 12 | 50-release fold: total preserved, shown ≥ 50, idempotent, monotone in N | `Fold.*` |

## Modelling steps, stated but not proved

- Expected log score = ∑ p log q needs E[y_s] = Y·p_s (multinomial mean). Taken as the model.
- The 37/256 reading assumes the 8 years are independent fair coins under "no better than naive".

## Doable later (bigger)

- §5 Dirichlet-multinomial mean Yμ and variance Yμ(1−μ)(Y+κ)/(1+κ). Mathlib has no Dirichlet
  distribution; a proof would go through the Beta-binomial marginal or Pólya urn moments.
- §11 76–84% band for 408 independent Bernoulli(0.8): a normal approximation, not an exact
  statement; an exact binomial bound could be checked numerically instead.

## Empirical, not for Lean

κ values and ranges (§4–5), the 4–7× over-dispersion table, the backtest result, calibration
coverage, MCMC convergence, the 7.6-fold swing, ln 51 ≈ 3.93 to two decimals, county counts,
scenario volumes. These are checked by recomputation and by Python property tests.
