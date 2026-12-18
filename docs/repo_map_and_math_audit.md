# UC-Placement-DS: repo map and math-document audit (2026-12-10)

Read-only review of `patrickdoyle314/UC-Placement-DS`, branch `fork-main` (HEAD f2cf415).

## What the model is
- Forecasts **shares**, not volume: expected releases = N × predicted share (state of national; county of state).
  N is a planning scenario (Low/Median/High = real FY totals), not forecast.
- Candidate model (`src/share_model.py`, PyMC): counts ~ DirichletMultinomial(Y, κ·μ), μ = softmax(α + ρ·log p_{t-1}).
  α zero-sum normal (σ ~ HalfNormal(0.5)), ρ ~ N(1, 0.25), κ ~ LogNormal(log 1000, 2). County model: shared ρ, κ, one "other" offset δ.
- Rolling-origin backtest FY2018–FY2025 vs naive (last year's shares); winner rule fixed in advance (both mean log scores better AND ≥6/8 wins, ties <0.0005 go to naive).
- **Result: the Bayesian model lost** (4/8 wins at both levels). Production uses the **fallback**: naive shares + Dirichlet noise with κ fitted by method of moments on miss ratios (`src/scenarios.py`), version (b) = one κ for 10 largest states (1,228), one for the other 41 (3,698); counties κ = 459. 10,000 Monte Carlo draws, multinomial "counting out", 80% ranges = 10th–90th percentiles. FY2020 excluded from scenarios and κ fit (AS-45).
- School-age = releases × f, f = 0.967 (FY2025 ORR age mix, λ = 0.863).

## Data
- MPI tabulation of ORR releases by state/county FY2014–FY2025 (xlsx, not committed; counties only when ≥50 releases).
- Census Vintage 2024 county age/sex estimates; Census 2023 cartographic boundaries; ORR UAC age data (Sep 2026 xlsx).
- All raw data is downloaded by hand to `data/raw/` (gitignored). Data is **annual** (fiscal year); no daily series exists in the sources.

## How it runs
`build_dataset.py` → `measure.py` → `share_baseline.py` → `run_sql.py` → `geography.py` → `build_findings_memo.py` → `share_model.py` (~30 min, 19 fits) → `scenarios.py` (~30 s) → `streamlit run app/streamlit_app.py`. Tests: `pytest` (fresh container: deps not installed; most tests need the raw data).

## Math document (`docs/math_methods_and_principles_2026-11-06.pdf`)
Checked numerically and found correct: DirMult mean/variance and the share-variance approximation (§5); softmax identities, shift invariance → zero-sum α, ρ=1/α=0 = naive, ρ=0 = constant, geometric-mean reading (§6); 37/256 ≈ 14.5% for ≥6/8 wins (§8); 76–84% coverage band for 408 independent Bernoulli(0.8) (§11); 583 state-years, 7.6-fold, ln 51 = 3.93; §4 ratios (CA 7.25² = 52.6, doc says 55: rounding); §5 κ ranges reproduce exactly from §4 table (level reading vs change reading).
Gamma-normalized version (b) (not a true Dirichlet) has negligible mean bias (simulated: 0.6799 vs 0.68).

Inconsistencies (mostly the PDF predating later repo decisions):
1. Low scenario: PDF 16,864 (FY2020); repo 24,259 (FY2025) after AS-45. Median now "lower of two middle years" of 10, not median of 11.
2. λ point estimate: PDF 8/13; repo 0.863 (AS-35). PDF also puts the point estimate at the lower end of λ's own range.
3. §7/§10 describe scenarios from the Bayesian posterior predictive; production runs the fallback, whose moment-fit κ and two-κ (non-Dirichlet) version (b) are not in the PDF.
4. County counts: PDF 109 FY2025 / 338 FY2022 / 393 ever; repo 110 / 339 / 394 after DC added (AS-42).
5. Sources say ORR age data "not yet downloaded"; README says downloaded 2026-11-04.
6. §4 "sd of change ÷ √2" assumes fluctuation around fixed levels, while the forecast assumes persistence (random walk); this is the source of §5's 2× κ range (AS-10 notes it).
7. §3 calls MAE "release-weighted" but its formula is an unweighted mean over 51 places (the weighting is across years).

## Lean fit
Good fit (Lean 4 + Mathlib, finite sums and Real.exp/log): softmax lemmas (§6), Gibbs' inequality / log-score propriety (§3), binomial tail 37/256, f ∈ [0,1] and school-age ≤ releases, quantiles commute with positive scaling (§12), share/reconciliation identities (§2, §9), invariants of the 50-release fold (sum preserved, no shown county <50).
Harder: Dirichlet-multinomial moments (Dirichlet not in Mathlib; doable but sizeable).
Not a fit: anything empirical (κ values, calibration, backtest winner, MCMC convergence). Code-vs-spec correctness is better served by property-based tests (Hypothesis) in Python.
