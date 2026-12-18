# Changelog

All notable changes to this project. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
dates are when the change was made.

## [Unreleased]

### Added
- **Lean formalization of the math document** (2026-12-18): `lean/` (Lean 4.36.0 + Mathlib) proves the
  mathematical claims of the math document (softmax identities, Gibbs' inequality, the 37/256 winner-rule
  tail, school-age bounds, quantile scaling, share identities, 50-release fold invariants). Builds with
  `lake build`, no `sorry`. Claim map in `lean/README.md`.
- **Simple share models study** (2026-12-10): `research/simple_models/` backtests five simple models
  against naive; all fail AS-20.
- **Repo map and math-document audit** (2026-12-10): `docs/repo_map_and_math_audit.md`.
- **Revised math document** (2026-12-10): `docs/math_methods_and_principles_2026-12-10.pdf`.
- **Property-based tests linking the code to the math document** (2026-12-10): `tests/test_properties.py`
  uses Hypothesis to check, on generated inputs, the statements of the math document the code implements:
  shares add to 1 (§2, §3, §5), Gibbs' inequality for the log score (§3), Dirichlet-multinomial mean and
  variance by simulation (§5), the moment fit of κ inverting (n + κ)/(1 + κ) (§5), softmax identities and
  ρ = 1, α = 0 reproducing naive (§6), ordered scenarios and percentiles commuting with f (§10, §12),
  school-age never above releases (§12), the 50-release rule losing no child (§12), and whole scenario tables
  passing the app's contract checks. Two known gaps are recorded as strict xfails: `fit_kappa` raises
  instead of returning κ = 1 when misses exceed what κ = 1 allows, and λ from ORR's counts can fall below
  the documented 8/13. `hypothesis` added to `requirements.txt`.

### Changed
- **Fork notes reworded** (2026-11-19): the README, the app's About text, the model card,
  `src/scenario_contract.py`, the register and this changelog describe the fork more briefly. No code,
  results or decisions changed.
- **FY2020 set aside in the scenario engine** (2026-11-18, in the fork, the owner's decision; AS-45). FY2020
  (16,864 releases) was far outside the usual range. It is no longer a scenario, and the changes into and out
  of it no longer help fit κ; it is still replayed in the calibration. Low is now 24,259 (FY2025), so its
  expected figures are FY2025's actual counts; Median and High are unchanged. κ: 1,228 for the 10 largest
  states (was 988), 3,698 for the other 41 (was 3,659), 459 for counties (was 404), so the large states'
  ranges are about 10% narrower. Version (b) is still chosen; pooled coverage is 83.1% for states (was 83.6%)
  and 85.7% for counties (was 86.3%), and the year-to-year swing is unchanged (AS-44). Updated:
  `src/scenarios.py`, `tests/test_scenarios.py`, `tests/test_acceptance.py` (FR-13), the app's definition
  of "Scenario", the results files, the register, the spec, the README and the model card.
- **The owner's answers on the register** (2026-11-17, in the fork). Confirmed as built: AS-37 (FY2025's age mix),
  AS-40 (version (b)), AS-13 (priors, county scoring) and AS-26 (the 50-release test). AS-43 Decided: last year's
  shares are the method. AS-24 kept Open with measured figures: counting out is worth 0 to 2 points of county
  coverage in most years and 6 to 8 in the two lowest-volume years. New AS-44 (Open): coverage swings from year
  to year (69% to 96%), which the pooled figure hides. AS-16 and AS-18 left for another day.
- **The fork's repository made public** (2026-11-16) at the project owner's direction. FSO and contract-lead
  sign-off was not yet recorded (AS-38). Before the change, all 23 commits were checked: no local-only
  folder (`alignment/`, `coaching/`, `writeups/`, `data/`, `exchange/outbox/`), key or personal detail is in them.

### Added
- **Share model, in the fork** (2026-11-16): `src/share_model.py`, built at the owner's direction (README,
  "How this was built"). A Dirichlet-multinomial model in PyMC for state shares and for
  county shares inside each state, backtested on FY2018–FY2025 against last year's shares.
  - **Result: last year's shares win at both levels** under the pessimistic winner rule (AS-20). The model
    beat naive in 4 of 8 years for states and 4 of 8 for counties; 6 are needed.
  - Writes `results/share_model_backtest.csv`, `share_model_backtest_checks.csv`, `share_model_summary.csv` and
    `share_model.json` (priors, sampler settings, diagnostics for all 19 fits, the floor check).
  - Every fit passed the sampler checks (R-hat at most 1.0062, bulk ESS at least
    1,076, no divergences).
  - `tests/test_share_model.py`: 11 unit tests, plus a recovery test on made-up data that runs with
    `UC_SLOW_TESTS=1`. All 20 acceptance tests now run and pass.
  - The scenario engine reads the backtest's result and says in `scenarios.json` that the share model did
    not beat last year's shares; its tables are unchanged.
  - `requirements.txt` now lists PyMC, ArviZ and Numba.
- **Scenario engine, in a fork of the repository** (2026-11-14): `src/scenarios.py`, built at the owner's
  direction (README, "How this was built"). It runs on the fallback (AS-39): FY2025's shares
  with a Dirichlet error model, children counted out with a multinomial, in two versions compared head to head
  (AS-40).
  - Writes `results/scenarios.json`, `scenario_releases.csv`, `scenario_calibration.csv`,
    `scenario_calibration_by_size.csv` and `scenario_variant_comparison.csv`. A rerun gives identical files.
  - The tables use version (b), picked by a rule in the code: its ranges held for 77.5% of the 10
    largest states' years (60.0% with one κ) and its mean interval score is 1.04 against
    1.13. Pooled coverage is 83.6% for states and 86.3% for counties.
  - The 50-release test for a county is worked out before any random draw (AS-26), so the same counties are
    shown whatever the seed.
  - `tests/test_scenarios.py`: 15 unit tests on made-up data, including that the κ fit recovers a known κ.
    The nine scenario acceptance tests now run and pass; the share-model ones stay skipped.
  - The app's Scenario tab shows the tables.
- **Assumptions register** (2026-11-10): `docs/ASSUMPTIONS.md` lists every assumption the project rests on
  (AS-01 onward) with its evidence, where it is used, a status (Decided, Design, Data, Open) and a dated
  history. Linked from the README and the spec.
- **Four model decisions confirmed by the owner** (2026-11-08), written into the spec and the acceptance tests:
  the floor for zero shares (AS-14), FY2014 as the first "last year" (AS-15), the winner rule (AS-20) and the
  school-age fraction (AS-34, AS-36). The scenario engine counts children out instead of multiplying (AS-24)
  and shows only counties listed in FY2025 (AS-25).
- **Fallback engine first** (2026-11-11, AS-39): the scenario engine is built on last year's shares with an
  error model before the Bayesian share model.
- After a logic check of the whole project on 2026-11-11, the owner's decisions on its findings:
  - **Pessimistic winner rule** (AS-20). The rule must hold under three scorings: the main one, naive with a
    floor of 0.5 of a release, and places with no releases the year before left out. New file in the spec:
    `results/share_model_backtest_checks.csv`. The tests round each log-score gap to six decimals, so a gap
    of exactly 0.0005 is no longer left to floating-point noise. Three new acceptance tests.
  - **Two versions of the fallback, compared head to head** (AS-40): one κ for all places, and one κ each
    for the 10 largest states and the other 41. New file in the spec:
    `results/scenario_variant_comparison.csv`, with coverage, range width and interval score by state size.
    One new acceptance test.
  - **The app shows coverage by state size** next to the pooled figure (`coverage_by_size` in
    `src/scenario_contract.py`), and its national figure for releases is the scenario's own total.
  - **One-county remainders are marked not publishable** (AS-41). The release table has two new columns,
    `unlisted_counties` and `publishable`. An "other counties" row that covers exactly one county is that
    county's own count: Delaware in FY2019, FY2021, FY2022 and FY2023, and the District of Columbia in FY2020.
    `exchange/export_exchange.py` now passes the flag on (it wrote `true` for every row), the manifest's
    threshold is 50, and the app leaves such a figure blank (`one_county_remainders`).
  - **Math document in the repository**: `docs/math_methods_and_principles_2026-11-06.pdf`, so the register's
    section references can be followed. It is the November 6 revision; the register's History overrides it.
  - AS-43: the owner's working view that a simpler model may serve better than the planned one.
- README Data table: the ORR age file (`data/raw/orr/UAC-Age-Data_Sep_2026_0.xlsx`, downloaded 2026-11-04).

### Changed
- **School-age point estimate** (2026-11-10, AS-35): λ, the part of ORR's 0–12 group aged 5 to 12, is 0.863 from
  ORR's own FY2026 split of 0–5 and 6–12, instead of 8/13 (ages spread evenly). The low–high range is unchanged.
- **AS-09 corrected** (2026-11-11): the state rank correlation of 0.985 or higher holds from FY2016 on; from
  FY2014 to FY2015, a pair the share model also uses, it is 0.983. The memo builder now computes that pair.
- Documents brought in line with the register (2026-11-11): the model card (FY2014's role, the winner rule, the
  fallback, 0–9 releases a year in the territories, the two floor scales), the README (status, FY2014, results
  figures), the problem statement, and a dated note on `docs/modeling_candidates.md`, whose county result is
  superseded. AS-24's evidence is now given as a theoretical case with the measured figures beside it.
- Findings memo: 71 counties were listed in all 11 years, of which 70 have a Census population figure (it said
  70); LISA p-values are described as one-sided; the next-phases paragraph matches the spec.
- README concentration results: what the Lorenz curves show, and why county curves (listed counties only) should be
  compared across years with care. In FY2020 and FY2025 only 73 and 109 counties were listed.

### Fixed
- **README status** (2026-11-12): it said this repository had been public since October 25. Current work is
  kept in a private repository; the public copy, UC-Public, holds the project through v0.6.2. The owner
  confirmed that FSO and contract-lead sign-off is still pending, so the sign-off sentences are unchanged (AS-38).
- **The District of Columbia was treated as a county that never reached 50 releases** (2026-11-11, AS-42).
  - MPI's county sheet has no row for DC, which it reports as a state, so DC had no county rows. In the county
    analysis it came out as "never listed, next to a cluster" (Low-High, p = 0.0001), although it had 50 or
    more releases in 10 of the 11 years.
  - `src/build_dataset.py` now gives DC a county row from its state total in those years. The release table
    has 3,684 rows (was 3,673), 2,400 of them county rows (was 2,389), for 394 counties (was 393).
  - New figures: 152 High-High counties, 59 after the false-discovery-rate correction (were 151 and 58);
    Low-High 98, 14 after the correction (were 100 and 15); county Moran's I 0.41 (was 0.40); cluster 1 has 55
    counties and 21.3% of releases (were 54 and 20.9%); the eight largest clusters hold 51.4% (was 51.1%).
    Listed counties per year rise by one in every year but FY2020: 110 in FY2025 (was 109), 339 in FY2022.
  - No conclusion changes. Regenerated: the release table, every county table and chart in `results/`, the
    exploratory notebook and the findings memo.
- **County clusters (LISA) depended on rounding and on whether numba was installed.**
  - Found in a clean rebuild on 2026-11-10. Installing PyMC (2026-11-07) also installed numba, and esda then
    switched to a different permutation engine. The county results changed: Low-Low went from 753 counties
    to 0, and High-High counties passing the false-discovery-rate correction went from 105 to 67.
  - Cause: most counties were never listed (value 0), so for a typical never-listed county about 44% of the
    9,999 shuffles tie the real statistic exactly. Whether a tie counted for or against significance was
    left to floating-point rounding. Without numba most ties fell on the "significant" side, which is where
    the 753 Low-Low counties came from.
  - `src/geography.py` now runs the LISA permutation test in NumPy with a seeded generator. A tie counts as
    at least as extreme on both sides. Results are identical with numba installed and with it blocked.
    Global Moran's I is unchanged.
  - New figures: 151 High-High counties at p < 0.05, of which 58 pass the correction (was 105); Low-Low 0
    (was 753); High-Low 0 (was 35); Low-High 100, 15 after the correction (was 112 and 45). The eight largest
    clusters still hold 51% of releases. Cluster 1 has 54 counties (was 53) and cluster 6 has 11 (was 12).
    States: Georgia drops out of High-High (p 0.052) and Ohio joins Low-Low; no state cluster passes the
    correction, as before.
  - Regenerated: `results/lisa_*.csv`, `results/figures/*_clusters.png`, `docs/findings_memo.md`
    (its methods section now explains the tie handling). The [0.5.0] note "105 of 151" is superseded.
  - `tests/test_geography.py`: two new checks. On a grid, a real High-High block is found but zeros among
    zeros are not called Low-Low. The same LISA run in two fresh Python processes, one with numba hidden,
    gives identical p-values.

## [0.6.2] - 2026-10-31 (concentration review)

The concentration measures were checked on their own against the dataset, the exploratory analysis and the BRD (FR-07, FR-08, NFR-03, NFR-07, NFR-08). The geography work was not
reviewed. Its memo's county bullet was rewritten because it depended on the concentration error fixed below.

### Fixed
- **County concentration counted every unlisted county in the nation as one place.**
  - That one "place" held 11%–37% of releases, so it drove the county HHI, effective number and top-10 share.
  - The old figures were 7–44 effective places, with the lump among the "top 10". They measured how many
    children fell below the threshold, not how concentrated counties are.
  - Counties are now counted one by one, and no unlisted county is split or estimated. Each unlisted county had
    at most 49 releases, so county HHI is a narrow range: `hhi_low` to `hhi`.
  - Corrected figures: 60–132 effective counties; the top 10 counties took 19%–33%.
  - Gini is now among the listed counties.
  - State figures are unchanged.
- FR-07 asks for Lorenz curves. `lorenz()` existed but nothing used it. Now written:
  - `results/lorenz_by_year.csv`
  - `results/figures/lorenz.png`
- FR-08 asks for a transition matrix for every consecutive year pair. Only the pooled matrix was written. Added
  `results/tier_transitions_by_year.csv`.
- The README's main Run steps skipped the concentration step. The geography step needs its parquet table, so a clean run in that order
  failed. The concentration steps are now included.

### Added
- `results/persistence_county_ranks.csv`: Spearman and Kendall rank correlations for counties published in both
  years of each pair (FR-08).
- `concentration_by_year.csv` columns: `hhi_low`, `effective_n_high`, `unlisted_share`. HHI is now rounded to
  5 decimals.
- README "Results: concentration and persistence": every year's figures, with how to read them.
- `tests/test_concentration.py`: 10 checks.
  - The county HHI range holds the true value however the unlisted counties are split.
  - The unlisted group never counts as one county.
  - One transition matrix per year pair.
  - Every year and year pair is present in the results (FR-07, FR-08).

### Changed
- `src/build_findings_memo.py` and `docs/findings_memo.md`: the county concentration bullet. Nothing else in
  the geography work changed; its other results are byte-identical.

### Notes
- All 23 Python files compile, with warnings treated as errors.
- The whole pipeline was run in a fresh copy of this commit, with only the raw downloads added:
  - every step in the README's Run order exits cleanly;
  - the app starts and answers its health check;
  - 45 tests pass and 8 skip;
  - all 36 regenerated tables, the charts, the memo and the notebook outputs are byte-identical to the
    committed ones.

## [0.6.1] - 2026-10-31 (exploratory analysis review)

The exploratory analysis was checked on its own against the dataset and the BRD, as v0.5.1 did for the dataset. The BRD items covered are
FR-05, FR-06, NFR-03, NFR-04, NFR-12 and the data review question.

### Fixed
- `notebooks/build_eda.py` used to read two outputs from `src/measure.py`: the parquet copy and the
  persistence table. A clean install run in the README's order (the dataset, then the notebook) failed.
  - It now reads the release table's CSV.
  - It computes the state rank correlations itself, with the same result as `src/measure.py` (0.985, FY2017 to FY2018).
- The notebook did not answer the data review question. Before any finding it now checks that:
  - listed counties plus "other counties" equal each state total (583 of 583 state-years);
  - states add up to the national total (11 of 11 years).
  The notebook stops if either check fails.
- Chart labels (NFR-12):
  - The state-share axis said "national releases", but the shares are of the 50 states and DC, as in the concentration and geography results.
  - The top-20 heatmap now says that a blank cell means under 50 and not published.
  - The state map defines school-age as ages 5–17.
- Finding 4's heading said "surge years". It now says "higher-volume years" (NFR-04, neutral language).

### Moved
- The per-year state and county maps (FR-06) moved into the exploratory notebook. Before, they were made by
  `src/maps_by_year.py` (v0.6.0), which needed the geography code. The script and its two images are removed.
  - `results/figures/state_maps_by_year.png`
  - `results/figures/county_maps_by_year.png`

### Added
- `tests/test_eda.py`: 4 checks on the saved notebook.
  - Five findings, each with a chart (FR-05).
  - Maps for every year (FR-06).
  - The reconciliation check ran and passed.
  - The builder reads only the release table and the raw boundary files.

### Notes
- The five finding sentences are unchanged except finding 2: it now gives the correlation to three decimals
  (0.985; it was "0.98").
- Three charts are byte-identical; three changed only in their labels.
- 36 tests pass; 8 acceptance tests skip until the share model and scenario engine are built.

## [0.6.0] - 2026-10-31 (app and tests; spec for the share model and scenario engine)

Work is now split with the project owner: the owner writes the share model, the scenario engine
and the written summary; this release adds what those plug into. The share model code is untouched.

### Added
- `app/streamlit_app.py`, `app/terms.py`: Streamlit + Plotly app (BRD FR-16 to FR-20).
  - Scenario selector; state and county maps; sortable tables with expected value and 80% range for every
    state, listed county and "other counties" figure; backtest coverage of the ranges.
  - History tab: published counts by year on maps, trends, years listed per county.
  - A plain-language glossary, and help text on every column.
  - The Scenario tab says the tables are not built yet until the engine's files exist.
- `src/scenario_contract.py`: the format of the scenario engine's three files and the checks run on them.
  Format, ranges, sums, and the 50-release rule: a county appears by itself only with 50+ expected releases.
  The app shows nothing from files that fail.
- `docs/spec_share_model_scenarios.md`: what the owner's share model and scenario engine must produce. It points to
  ORR's age data (children in care, XLSX) for the school-age measure.
- `tests/test_acceptance.py`: 8 acceptance tests for the share model and scenario engine, mapped to FR-12 to FR-15, FR-19, NFR-03 and
  NFR-10. They skip until the owner's outputs exist.
- `tests/test_app.py`: 13 tests.
  - The checks catch each kind of problem.
  - The app offers three scenarios; choosing one refreshes the tables.
  - No county under 50 is shown by itself; every column is defined; failing files are not shown.
  - They run on synthetic files from `tests/fixtures/make_scenario_fixture.py`.
- `tests/test_build_dataset.py`: 6 unit tests of the reshaping step on made-up counties (NFR-08).
  - One row per year and place; unpublished cells get no row; FIPS and key are carried.
  - Other counties = state minus listed, with population left blank when a county is unmatched.
  - Reconciliation flags counties above their state total.
- `src/maps_by_year.py`: state and county maps for every fiscal year, FY2015–FY2025, on a shared scale (FR-06).
  - `results/figures/state_maps_by_year.png`
  - `results/figures/county_maps_by_year.png`
- README sections:
  - Fiscal-year alignment for every source (FR-04).
  - The app.
  - Limitations (NFR-09).
  - How this was built.
- `requirements.txt`: streamlit, plotly.

### Changed
- `src/build_dataset.py`: the reshaping step moved out of `main()` into `reshape()`, which reads and writes no
  files, so it can be unit-tested. The three dataset CSV files are byte-identical.

### Notes
- 32 tests pass; 8 acceptance tests skip until the share model and scenario engine are built.
- New code uses shorter comments than the earlier HOW TO READ blocks.

## [0.5.1] - 2026-10-27 (dataset review)

### Fixed
- README dataset results said Puerto Rico and the Virgin Islands had 1–9 releases a year; together they had
  0–9, with none in FY2014–FY2016 or FY2021.
- `src/build_dataset.py`: two comments broken across lines mid-sentence, and a comment that named only the
  Virgin Islands as missing from the Census county file (Puerto Rico is missing too).

### Changed
- `src/build_dataset.py` comments: a Layout part in HOW TO READ THIS FILE; why a blank MPI state cell counts
  as 0 releases (MPI's own total column does the same); why Connecticut's "other counties" population stays
  blank; long end-of-line comments moved to their own lines. Comments only: the syntax tree matches v0.5.0,
  and the three dataset CSV files are byte-identical.
- README Data table gives the Census file's size and download date. The dataset findings add the 15 blank state
  cells and note that population comes from the Vintage 2024 estimates while the ACS join is pending.

### Notes
- The dataset was checked against the plan of record: `python src/build_dataset.py` gives 3,673 rows, 648 of 648
  reconciliation checks pass, and the 4 Connecticut counties are the only FIPS misses; 13 tests pass.
- Still pending: FSO and contract-lead approval of the problem statement; ACS language data (needs a Census
  API key); a Connecticut county-to-planning-region crosswalk, which would change the exploratory and geography county
  counts.

## [0.5.0] - 2026-10-26 (geography)

### Added
- `src/geography.py`: global Moran's I and local clusters (LISA) for states (releases per 1,000 school-age
  children) and counties (years listed with 50+ releases, a published fact only), Moran's I for each fiscal
  year, neighboring High-High counties grouped into named clusters, false-discovery-rate counts, and release
  shares compared with school-age population shares (listed counties, other counties as one group, and the
  70 counties listed every year). Tables in `results/`, charts in `results/figures/`.
- `src/build_findings_memo.py` and `docs/findings_memo.md`: the findings memo on concentration,
  stability and geography, with every number read from `results/`. It answers the check-in question: state
  shares are stable enough that last year predicts next year; county counts move with national volume.
- County size tiers and their Markov transition matrix in `src/measure.py` (`results/tier_transitions.csv`,
  `results/county_tiers_by_year.csv`): the concentration plan item that had not been built yet.
- `tests/test_geography.py`: tiers, Moran's I on known patterns, cluster grouping, the school-age ratio, and a
  check that tier counts match the published county rows (13 tests in all).
- `esda` in `requirements.txt`.

### Notes
- With 49 states, no single state cluster passes the false-discovery-rate correction; the memo calls them
  suggestive. 105 of 151 High-High counties pass it.
- Connecticut's four listed counties are left out of the county map statistics (its 2023 Census counties are
  planning regions).

## [0.4.2] - 2026-10-26

### Changed
- Comments for readers learning Python: every Python and SQL file now opens with a "HOW TO READ THIS FILE"
  block (business purpose, layout, Python ideas used), with notes through the code on why each step exists
  and which Python, pandas or SQL technique it uses. README gains a "Reading the code" section.
- The notebook builder's comments also appear inside the notebook's code cells; `notebooks/eda.ipynb`
  was regenerated with identical outputs and byte-identical figures.
- Comments and docstrings only: syntax trees match the previous version file by file (notebook cell code
  included; SQL compared without comments); tests pass.

## [0.4.1] - 2026-10-25

### Changed
- Repository made public on GitHub at the project owner's direction (was private pending sign-off).
  README and problem statement status updated; the alignment notes with MP stay local and unpublished.

## [0.4.0] - 2026-10-25 (exploratory analysis)

### Added
- `notebooks/eda.ipynb`: five findings, each with a chart (national releases by year, top state shares,
  top 20 counties over time, listed vs other counties, state and county maps); outputs saved in the notebook.
- `notebooks/build_eda.py`: builds and runs the notebook so it stays reproducible.
- `results/figures/`: the notebook's charts.
- `data/raw/geo/`: Census Bureau 2023 cartographic boundary files (states and counties, 1:20m), not committed.
- `requirements.txt`: GeoPandas, and nbformat / nbclient / ipykernel for building the notebook.

### Changed
- README status: the dataset, exploratory analysis and concentration measures done (the concentration measures had landed before the exploratory analysis).

## [0.3.0] - 2026-10-23

### Added
- `src/measure.py` (pandas + NumPy): concentration (HHI, effective number, Gini, top-10 share, Lorenz) and
  persistence (Spearman, Kendall) by fiscal year; writes the parquet table.
- `src/share_baseline.py`: share model baselines and backtest (last year's shares: 0.212 share points).
- `docs/MODEL_CARD_share_model.md`: model card, including the planned Dirichlet-multinomial model.
- `sql/state_ranks.sql`: CTEs and window functions (`RANK`, `LAG`, running `SUM`) over parquet with DuckDB;
  `src/run_sql.py` runs it.
- `tests/`: pytest checks (metrics, reconciliation, SQL matches pandas).
- `results/`: aggregate outputs.
- `requirements.txt`: pandas, pyarrow, DuckDB, pytest.

## [0.2.1] - 2026-10-22

### Added
- `requirements.txt`, including `matplotlib` and `python-docx` for reporting, `scipy` for analysis and backtests,
  and `libpysal` for spatial weights (Moran's I and LISA in the geography step; brings in `geopandas`, `shapely`, `pandas`).

## [0.2.0] - 2026-10-22

### Added
- `docs/modeling_candidates.md`: ranked predictive candidates for service planning.
- `src/probes/share_backtest.py`: how predictable next year's state and county shares are (last year's shares: 0.206 share-point error at state level).

## [0.1.1] - 2026-10-22

### Added
- Private GitHub repository (github.com/patrickdoyle314/UC-Placement); public only after FSO and
  contract-lead sign-off.
- README section "Built alongside another project", linking to the MP repository.

### Changed
- README and problem statement status: private on GitHub instead of local only.

## [0.1.0] - 2026-10-22 (scope and data assembly)

### Added
- Project folder, separate from the MP project and adjacent to it (`../MP`).
- `docs/portfolio_plan_2026-10-20.docx`: plan of record.
- `docs/problem_statement.md`: one-page problem statement, draft for FSO and contract-lead review.
- `data/raw/mpi/`: MPI release file, FY2014–FY2025 (133,945 bytes, downloaded 2026-10-22).
- `data/raw/census/cc-est2024-agesex-all.csv`: Census Vintage 2024 county population by age.
- `src/build_dataset.py`: one row per fiscal year × geography, keyed by county FIPS; "other counties"
  row per state; Census total and ages 5–17 population joined; reconciliation and unmatched-county reports.
- `exchange/` (contract v1.0, same core as MP's) and `exchange/export_exchange.py`.
- `alignment/align_mp.py`: coincidence checks that read only the two exchange outboxes and use MP's
  child measures only. Local only.

### Moved
- From MP: the MPI file (was `MP/data/mpi/`) and the alignment notes (was `MP/alignment/`).
  The old MP alignment script, which read MP's person-level table, is replaced by `alignment/align_mp.py`.

### Found
- 648 of 648 reconciliation checks pass once Puerto Rico and the U.S. Virgin Islands are included.
- 4 Connecticut counties have no FIPS match (Census uses planning regions since 2022).
- The MPI file includes FY2014, which the plan lists as unavailable.

### Pending
- FSO and contract-lead approval of the problem statement.
- ACS language-spoken-at-home join (needs a Census API key).
- Connecticut county-to-planning-region crosswalk.
