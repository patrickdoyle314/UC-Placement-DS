"""Property-based tests: the code does what the math document says, for any input, not just one example.

Each test names the section of docs/math_methods_and_principles_2026-11-06.pdf whose statement it checks.
The other test files feed one hand-made input with a known answer; here Hypothesis generates hundreds of
inputs (including awkward ones: zeros, one category, tiny and huge totals) and the statement must hold for
every one of them. When it fails, Hypothesis shrinks the input to the smallest one that still breaks it.
"""
# ===================================================================================================
# HOW TO READ THIS FILE
# Business purpose: the math document is the promise made to readers; the code is what actually runs.
# These tests are the bridge between them. A statement such as "shares add to 1" or "school-age figures
# can never exceed releases" is written once as a Python assertion and checked on many generated inputs.
#
# Two kinds of statements:
#   exact      identities that must hold to rounding error on every input (sums, orderings, the 50-release
#              rule, rho = 1 reproducing naive). These use many examples.
#   in law     statements about distributions (Dirichlet-multinomial mean and variance). These are checked
#              by simulation, with a tolerance of several standard errors, on fewer examples.
#
# Hypothesis runs with derandomize=True: the same inputs every run, so a pass or fail is reproducible.
#
# Python ideas: hypothesis.given and strategies (st.integers, st.lists, st.floats, st.composite), assume()
# to skip inputs outside a statement's conditions, settings, pytest.mark.xfail(strict=True) for a known gap.
# ===================================================================================================
import math

import numpy as np
import pandas as pd
import pytest
from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st

from src import scenario_contract as contract
from src import scenarios as sc
from src import share_baseline as sb
from src import share_model as sm

EXACT = settings(max_examples=300, deadline=None, derandomize=True)
IN_LAW = settings(max_examples=25, deadline=None, derandomize=True)  # each example simulates 10,000 years
SLOW = settings(max_examples=30, deadline=None, derandomize=True,
                suppress_health_check=[HealthCheck.function_scoped_fixture])    # each example builds whole scenario tables

counts = st.lists(st.integers(0, 100_000), min_size=1, max_size=60).map(lambda v: np.array(v, dtype=float))
positive_counts = st.lists(st.integers(1, 100_000), min_size=2, max_size=60).map(lambda v: np.array(v, dtype=float))
kappas = st.floats(1.0, 1e6)
fractions = st.floats(0.0, 1.0)


# =================================================================================== section 2: shares add to 1

@EXACT
@given(counts)
def test_starting_shares_are_positive_and_add_to_one(last):
    """Section 2: sum_s p_s = 1. Section 6: the floor keeps every share above zero, even a count of zero."""
    p = sc.starting_shares(last)
    assert (p > 0).all()
    assert p.sum() == pytest.approx(1.0, abs=1e-12)


@EXACT
@given(counts, st.sampled_from([sb.EPS, sm.CHECK_FLOOR]))
def test_naive_forecast_is_starting_shares_and_adds_to_one(last, floor):
    """Section 3: naive = last year's shares with the floor; the scenario engine and the backtest agree."""
    p = sm.naive(last, floor)
    assert p.sum() == pytest.approx(1.0, abs=1e-12)
    if floor == sb.EPS:
        np.testing.assert_allclose(p, sc.starting_shares(last), rtol=1e-12)


@EXACT
@given(st.lists(st.lists(st.integers(0, 50_000), min_size=4, max_size=4), min_size=4, max_size=8),
       st.sampled_from(["naive", "mean3", "pooled"]))
def test_every_baseline_forecast_adds_to_one(rows, method):
    """Section 3: each baseline rule is a set of shares (positive, adding to 1), for any history."""
    wide = pd.DataFrame(rows, index=range(2015, 2015 + len(rows)), columns=list("ABCD"), dtype=float)
    p = sb.predict(wide, 2015 + len(rows), method)
    assert (p > 0).all()
    assert p.sum() == pytest.approx(1.0, abs=1e-9)


@IN_LAW
@given(positive_counts, st.one_of(kappas, st.lists(kappas, min_size=60, max_size=60)), st.integers(0, 2**32 - 1))
def test_drawn_shares_add_to_one_with_one_or_many_kappas(last, kappa, seed):
    """Section 5: theta is a set of shares. Also for version (b), one kappa per place (gamma, then rescaled)."""
    kappa = kappa if isinstance(kappa, float) else np.array(kappa[:len(last)])
    theta = sc.draw_shares(np.random.default_rng(seed), sc.starting_shares(last), kappa)
    assert (theta >= 0).all()
    np.testing.assert_allclose(theta.sum(axis=1), 1.0, rtol=1e-9)


@st.composite
def state_with_counties(draw):
    """A state's total and its listed counties; "other counties" is whatever is left (0 or more)."""
    listed = draw(st.lists(st.integers(50, 20_000), min_size=0, max_size=8))
    other = draw(st.integers(0, 20_000))
    return listed, other


@EXACT
@given(state_with_counties(), st.integers(2014, 2025))
def test_listed_counties_plus_other_counties_equal_the_state(state, year):
    """Section 2: o_s = y_s - sum of listed counties, so the county shares plus other's share add to 1."""
    listed, other = state
    keys = [f"TX-{i}" for i in range(len(listed))]
    h = sc.History(national=pd.Series(dtype=int),
                   states=pd.DataFrame({"TX": [float(sum(listed) + other)]}, index=[year]),
                   counties={(year, "TX"): pd.Series(listed, index=keys, dtype=float)} if listed else {},
                   state_names={"TX": "Texas"}, county_info=pd.DataFrame())
    cats = sc.category_counts(h, "TX", year, keys)
    assert cats.sum() == sum(listed) + other
    assert cats[-1] == other
    if cats.sum() > 0:
        assert (cats / cats.sum()).sum() == pytest.approx(1.0)


# =================================================================================== section 3: the log score

@EXACT
@given(positive_counts, st.data())
def test_log_score_is_best_at_the_true_shares(actual, data):
    """Section 3, Gibbs' inequality: no forecast scores better on average than the actual shares themselves."""
    raw = np.array(data.draw(st.lists(st.floats(1e-6, 1.0), min_size=len(actual), max_size=len(actual))))
    pred = raw / raw.sum()
    _, truth = sb.score(actual / actual.sum(), actual)
    _, other = sb.score(pred, actual)
    assert other <= truth + 1e-12


@EXACT
@given(positive_counts)
def test_even_spread_scores_log_one_over_places(actual):
    """Section 3: spreading releases evenly over S places scores log(1/S) (-3.93 for 51), whatever happened."""
    S = len(actual)
    _, log_score = sb.score(np.full(S, 1 / S), actual)
    assert log_score == pytest.approx(math.log(1 / S))


# =================================================================================== section 5: Dirichlet-multinomial

@st.composite
def dirmult_case(draw):
    """Expected shares, kappa and a national total where 10,000 draws pin down a mean and a variance."""
    mu = sc.starting_shares(np.array(draw(st.lists(st.integers(20, 1000), min_size=2, max_size=6)), dtype=float))
    kappa = draw(st.floats(5.0, 20_000.0))
    total = draw(st.integers(50, 200_000))
    assume(kappa * mu.min() >= 2)  # very lopsided shares with tiny kappa: heavy tails, too few draws to judge
    return mu, kappa, total


@IN_LAW
@given(dirmult_case(), st.integers(0, 2**32 - 1))
def test_simulated_counts_have_the_dirichlet_multinomial_mean_and_variance(case, seed):
    """Section 5: E[y_s] = Y mu_s and Var(y_s) = Y mu_s (1 - mu_s) (Y + kappa) / (1 + kappa).

    simulate_states starts from counts, so the counts are chosen to give mu exactly (same floor, same rescale).
    """
    mu, kappa, total = case
    last = mu * 1e6  # starting_shares(last) == mu up to the floor, which is negligible at this scale
    y = sc.simulate_states(np.random.default_rng(seed), last, kappa, total)
    mean, var = total * mu, total * mu * (1 - mu) * (total + kappa) / (1 + kappa)
    assert (y.sum(axis=1) == total).all()  # counting out: every simulated year has exactly the scenario's total
    assert (np.abs(y.mean(axis=0) - mean) <= 5 * np.sqrt(var / sc.DRAWS) + 1e-9).all(), "mean off"
    assert np.allclose(y.var(axis=0, ddof=1), var, rtol=0.15), "variance off"


@IN_LAW
@given(dirmult_case(), st.integers(0, 2**32 - 1))
def test_drawn_shares_have_the_dirichlet_mean_and_variance(case, seed):
    """Section 5: with one kappa, theta ~ Dirichlet(kappa mu): E[theta] = mu, Var(theta) = mu (1 - mu) / (1 + kappa)."""
    mu, kappa, _ = case
    theta = sc.draw_shares(np.random.default_rng(seed), mu, kappa)
    var = mu * (1 - mu) / (1 + kappa)
    assert (np.abs(theta.mean(axis=0) - mu) <= 5 * np.sqrt(var / sc.DRAWS)).all()
    assert np.allclose(theta.var(axis=0, ddof=1), var, rtol=0.15)


@EXACT
@given(st.floats(1e-4, 1 - 1e-4), st.floats(1.0, 1e6), st.integers(1, 10**6))
def test_share_variance_identity(mu, kappa, total):
    """Section 5: Var(y)/Y^2 = mu (1 - mu) (1 + kappa/Y) / (1 + kappa), an exact rewriting, not an approximation."""
    count_var = total * mu * (1 - mu) * (total + kappa) / (1 + kappa)
    assert count_var / total**2 == pytest.approx(mu * (1 - mu) * (1 + kappa / total) / (1 + kappa), rel=1e-9)


@EXACT
@given(st.lists(st.integers(2, 200_000), min_size=1, max_size=40), st.floats(1.5, 1e7))
def test_fit_kappa_inverts_the_expected_miss_ratio(ns, kappa):
    """Section 5 via scenarios.fit_kappa: each miss ratio averages (n + kappa)/(1 + kappa) under the model.

    Given ratios equal to those expectations, the moment fit must return kappa itself.
    """
    n = np.array(ns, dtype=float)
    ratios = pd.DataFrame({"n": n, "ratio": (n + kappa) / (1 + kappa)})
    assume(ratios.ratio.sum() - len(n) > 1e-6 * len(n))  # with n near 1 every kappa fits: nothing to recover
    assert sc.fit_kappa(ratios) == pytest.approx(kappa, rel=1e-6)


@EXACT
@given(st.lists(st.tuples(st.integers(10, 100_000), st.floats(0.0, 500.0)), min_size=1, max_size=30),
       st.floats(1.01, 10.0))
def test_bigger_misses_mean_smaller_kappa(rows, factor):
    """Section 5: a small kappa means shares swing widely. Scaling every miss up can only lower the fitted kappa."""
    ratios = pd.DataFrame(rows, columns=["n", "ratio"])
    assume(factor * ratios.ratio.sum() <= ((ratios.n + 1) / 2).sum())  # within what kappa >= 1 can explain; see below
    assert sc.fit_kappa(ratios.assign(ratio=ratios.ratio * factor)) <= sc.fit_kappa(ratios) * (1 + 1e-9)


@pytest.mark.xfail(strict=True, raises=ValueError,
                   reason="fit_kappa guards the 'no extra spread' end (returns 1e8) but not the other end: misses "
                          "larger than kappa = 1 allows make brentq raise instead of returning kappa = 1")
@EXACT
@given(st.lists(st.integers(2, 100_000), min_size=1, max_size=30), st.floats(1.01, 100.0))
def test_fit_kappa_handles_misses_beyond_kappa_one(ns, factor):
    """Section 5: the ratio's expectation (n + kappa)/(1 + kappa) is at most (n + 1)/2 on the search range
    kappa >= 1. If the real misses are bigger still, the fit should stop at kappa = 1, as it stops at the top."""
    n = np.array(ns, dtype=float)
    ratios = pd.DataFrame({"n": n, "ratio": factor * (n + 1) / 2})
    assert sc.fit_kappa(ratios) == pytest.approx(1.0)


# =================================================================================== section 6: softmax and rho

logits = st.lists(st.floats(-50, 50), min_size=1, max_size=60).map(np.array)


@EXACT
@given(logits, st.floats(-100, 100))
def test_softmax_is_shares_and_ignores_a_common_shift(z, c):
    """Section 6: softmax gives positive shares adding to 1, and adding the same number to every alpha changes
    nothing (the reason the alphas are made to sum to 0)."""
    p = sm.softmax(z)
    assert (p > 0).all() and p.sum() == pytest.approx(1.0)
    np.testing.assert_allclose(sm.softmax(z + c), p, rtol=1e-9, atol=1e-300)


@EXACT
@given(positive_counts, st.integers(1, 5))
def test_rho_one_alpha_zero_is_naive(last, n_draws):
    """Section 6 table: rho = 1 and all alpha = 0 give last year's shares, with the floor (naive), at both levels."""
    S = len(last)
    state = sm.forecast("state", {"alpha": np.zeros((n_draws, S)), "rho": np.ones(n_draws)}, last)
    county = sm.forecast("county", {"rho": np.ones(n_draws), "delta": np.zeros(n_draws)}, last)
    np.testing.assert_allclose(state, sm.naive(last), rtol=1e-9)
    np.testing.assert_allclose(county, sm.naive(last), rtol=1e-9)


@EXACT
@given(positive_counts, positive_counts)
def test_rho_zero_ignores_last_year(a, b):
    """Section 6 table: rho = 0 gives softmax(alpha), the same every year whatever last year looked like."""
    S = min(len(a), len(b))
    alpha = np.linspace(-1, 1, S)[None, :]
    draws = {"alpha": alpha, "rho": np.zeros(1)}
    np.testing.assert_allclose(sm.forecast("state", draws, a[:S]), sm.forecast("state", draws, b[:S]), rtol=1e-9)
    np.testing.assert_allclose(sm.forecast("state", draws, a[:S]), sm.softmax(alpha[0]), rtol=1e-9)


@EXACT
@given(positive_counts, st.floats(0.0, 2.0), st.data())
def test_softmax_mean_is_weighted_geometric_mean(last, rho, data):
    """Section 6: mu_s proportional to e^alpha_s p_s^rho."""
    alpha = np.array(data.draw(st.lists(st.floats(-3, 3), min_size=len(last), max_size=len(last))))
    mu = sm.forecast("state", {"alpha": alpha[None, :], "rho": np.array([rho])}, last)
    direct = np.exp(alpha) * sm.naive(last) ** rho
    np.testing.assert_allclose(mu, direct / direct.sum(), rtol=1e-9)


# =================================================================================== section 10: scenarios and percentiles

@EXACT
@given(st.dictionaries(st.integers(2014, 2025), st.integers(0, 200_000), min_size=12, max_size=12))
def test_scenarios_are_ordered_real_years(national):
    """Section 10: low, median and high are real national totals of FY2015-FY2025 (FY2020 set aside, AS-45), in order."""
    national = pd.Series(national)
    low, median, high = sc.scenario_volumes(national)
    assert low["national_releases"] <= median["national_releases"] <= high["national_releases"]
    for s in (low, median, high):
        assert s["source_fiscal_year"] in sc.ANALYSIS_YEARS and s["source_fiscal_year"] not in sc.EXCLUDED_YEARS
        assert national[s["source_fiscal_year"]] == s["national_releases"]


@EXACT
@given(st.lists(st.floats(0, 1e6), min_size=1, max_size=200).map(np.array), st.floats(0.0, 1.0))
def test_percentiles_commute_with_scaling(x, f):
    """Section 12: since f is fixed, the school-age range is the release range times f (Q(f x) = f Q(x), f >= 0)."""
    q = [100 * r for r in sc.RANGE]
    np.testing.assert_allclose(np.percentile(f * x, q), f * np.percentile(x, q), rtol=1e-9, atol=1e-6)


@EXACT
@given(st.lists(st.integers(0, 200_000), min_size=1, max_size=300).map(np.array), fractions)
def test_school_age_never_exceeds_releases_and_ranges_are_ordered(draws, f):
    """Section 12: school_age = f x releases with 0 <= f <= 1, so it can never exceed releases; and every row
    has 0 <= lower_80 <= expected <= upper_80 in whole children."""
    releases, school = sc.measure_rows({}, draws, f)
    for row in (releases, school):
        assert 0 <= row["lower_80"] <= row["expected"] <= row["upper_80"]
        assert all(isinstance(row[k], int) for k in ("lower_80", "expected", "upper_80"))
    for k in ("lower_80", "expected", "upper_80"):
        assert school[k] <= releases[k]
    assert releases["expected"] == round(draws.mean())


# =================================================================================== section 12: the 50-release rule

@st.composite
def county_case(draw):
    """Simulated county draws (last column: other counties) and each listed county's expected releases."""
    k = draw(st.integers(1, 8))
    rows = draw(st.integers(1, 50))
    flat = draw(st.lists(st.integers(0, 5_000), min_size=rows * (k + 1), max_size=rows * (k + 1)))
    expected = np.array(draw(st.lists(st.floats(0, 500), min_size=k, max_size=k)))
    return np.array(flat).reshape(rows, k + 1), expected


@EXACT
@given(county_case())
def test_fold_small_shows_only_counties_at_50_and_loses_no_child(case):
    """Section 12: a county gets its own row only at 50+ expected releases; the rest go into other counties,
    draw by draw, before percentiles are taken. No child is lost or counted twice."""
    county_draws, expected = case
    shown, other = sc.fold_small(county_draws, expected)
    assert (expected[shown] >= sc.THRESHOLD).all()
    assert (np.delete(expected, shown) < sc.THRESHOLD).all()
    assert (county_draws[:, shown].sum(axis=1) + other == county_draws.sum(axis=1)).all()


@EXACT
@given(county_case(), st.integers(0, 2**32 - 1))
def test_fold_small_depends_on_expected_not_on_the_draws(case, seed):
    """Section 12 / fold_small docstring: which counties show is decided by expected releases, so the seed
    cannot move a county across the line."""
    county_draws, expected = case
    shuffled = np.random.default_rng(seed).permuted(county_draws, axis=0)[::-1]
    assert (sc.fold_small(county_draws, expected)[0] == sc.fold_small(shuffled, expected)[0]).all()


@EXACT
@given(st.integers(0, 200_000), st.floats(0, 1), st.lists(st.integers(0, 50_000), min_size=1, max_size=10))
def test_expected_county_releases_split_the_state_exactly(total, state_share, cats):
    """Section 9: county expectation = N x state share x county share; with other counties they add to N x state share."""
    last = np.array(cats, dtype=float)
    listed = sc.expected_county_releases(total, state_share, last)
    other = total * state_share * sc.starting_shares(last)[-1]
    assert listed.sum() + other == pytest.approx(total * state_share, rel=1e-9, abs=1e-9)
    assert (listed >= 0).all()


@IN_LAW
@given(st.lists(st.integers(0, 3_000), min_size=1, max_size=6), st.integers(0, 2**32 - 1), st.floats(10.0, 5_000.0))
def test_county_draws_add_up_to_their_state_draw(cats, seed, kappa):
    """Section 10: each state's simulated children are counted out across its counties, so every county row
    plus other counties equals that state's draw exactly."""
    rng = np.random.default_rng(seed)
    state_draws = rng.integers(0, 10_000, size=sc.DRAWS)
    county = sc.simulate_counties(rng, state_draws, np.array(cats, dtype=float), kappa)
    assert (county.sum(axis=1) == state_draws).all()


# =================================================================================== sections 10 and 12 end to end

@st.composite
def small_history(draw):
    """A made-up base year: 2-5 states, some with listed counties, and a scenario total."""
    n_states = draw(st.integers(2, 5))
    states, counties, info = {}, {}, {}
    for s in range(n_states):
        code = f"S{s}"
        listed = draw(st.lists(st.integers(50, 8_000), max_size=4))
        states[code] = float(sum(listed) + draw(st.integers(0, 8_000)))
        if listed:
            keys = [f"{code}-{i}" for i in range(len(listed))]
            counties[(sc.BASE_YEAR, code)] = pd.Series(listed, index=keys, dtype=float)
            for i, k in enumerate(keys):
                info[k] = {"county_fips": f"{s:02d}{i:03d}", "county_name": f"County {k}"}
    h = sc.History(national=pd.Series(dtype=int),
                   states=pd.DataFrame(states, index=[sc.BASE_YEAR]),
                   counties=counties, state_names={c: f"State {c}" for c in states},
                   county_info=pd.DataFrame.from_dict(info, orient="index", columns=["county_fips", "county_name"]))
    total = draw(st.integers(100, 150_000))
    return h, total


@SLOW
@given(small_history(), st.floats(20.0, 5_000.0), st.floats(20.0, 5_000.0), fractions)
def test_scenario_table_passes_the_contract(monkeypatch_draws, case, kappa_state, kappa_county, f):
    """Sections 10 and 12 together: for any base year the table passes the same checks the app runs
    (every county row at 50+, school-age <= releases, ordered ranges, states = counties + other counties,
    states add to the scenario's total, within the rounding allowance)."""
    h, total = case
    volumes = [{"id": sid, "label": sid.capitalize(), "national_releases": total, "source_fiscal_year": 2025}
               for sid in contract.SCENARIOS]
    table = sc.scenario_table(h, volumes, kappa_state, kappa_county, f)
    manifest = {k: None for k in contract.MANIFEST_KEYS} | {
        "scenarios": volumes, "range": list(sc.RANGE),
        "measures": [{"id": m, "label": m, "definition": m} for m in contract.REQUIRED_MEASURES]}
    calibration = pd.DataFrame(columns=contract.CALIBRATION_COLUMNS)
    assert contract.problems(manifest, table, calibration) == []


# =================================================================================== section 12: the school-age fraction

@EXACT
@given(st.lists(st.floats(0.01, 1.0), min_size=4, max_size=4), st.floats(8 / 13, 1.0))
def test_school_age_fraction_two_forms_agree_and_lie_in_unit_interval(raw, lam):
    """Section 12: f = share(13-17) + lambda x share(0-12) = 1 - (1 - lambda) x share(0-12), and 0 <= f <= 1."""
    s012, s1314, s1516, s17 = np.array(raw) / sum(raw)
    f_doc = s1314 + s1516 + s17 + lam * s012
    f_code = 1 - (1 - lam) * s012
    assert f_doc == pytest.approx(f_code, abs=1e-12)
    assert 0 <= f_code <= 1


def _age_mix_with(monkeypatch, shares_by_year, lam):
    monkeypatch.setattr(sc, "orr_age_tables", lambda path=None: (shares_by_year, lam))
    return sc.age_mix()


age_years = st.lists(st.lists(st.floats(0.01, 1.0), min_size=4, max_size=4), min_size=1, max_size=6)


def _shares(year_rows):
    groups = ["0-12", "13-14", "15-16", "17+"]
    return {2025 - i: dict(zip(groups, np.array(r) / sum(r))) for i, r in enumerate(year_rows)}


@EXACT
@given(age_years, st.floats(8 / 13, 1.0))
def test_point_school_age_fraction_lies_in_its_range(year_rows, lam):
    """Section 12: the range runs from lambda = 8/13 in ORR's lowest year to lambda = 1 in its highest, so a
    point estimate with 8/13 <= lambda <= 1 lies inside it."""
    with pytest.MonkeyPatch.context() as mp:
        mix = _age_mix_with(mp, _shares(year_rows), lam)
    assert 0 <= mix["low"] <= mix["school_age_fraction"] <= mix["high"] <= 1


def _age_workbook(path, under6, six_to_12):
    """A minimal ORR age file: the yearly share table, then the month-end counts by age group."""
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    for row in (["Age", "FY2025"], ["0-12", 0.1], ["13-14", 0.2], ["15-16", 0.3], ["17*", 0.4], [None],
                ["Age Group", "Oct"], ["0-5", under6], ["6-12", six_to_12], ["13-14", 1], ["15-16", 1], ["17", 1]):
        ws.append(row)
    wb.save(path)


@pytest.mark.xfail(strict=True, reason="orr_age_tables' lambda can fall below 8/13 (down to 1/6) when there are "
                                       "many under-6s; the math doc states 8/13 <= lambda <= 1 and nothing enforces it")
@settings(max_examples=60, deadline=None, derandomize=True)
@given(st.integers(0, 10_000), st.integers(0, 10_000))
def test_lambda_from_orr_counts_respects_the_documented_bounds(under6, six_to_12):
    """Section 12 says 8/13 <= lambda <= 1. orr_age_tables computes lambda = (6-12 + (0-5)/6) / (0-5 + 6-12),
    which spreads ages evenly within 0-5 only; it falls below 8/13 whenever 6-12 < 7/6 x 0-5."""
    import tempfile
    from pathlib import Path
    assume(under6 + six_to_12 > 0)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "age.xlsx"
        _age_workbook(path, under6, six_to_12)
        _, lam = sc.orr_age_tables(path)
    assert 8 / 13 - 1e-12 <= lam <= 1 + 1e-12


@pytest.fixture
def monkeypatch_draws(monkeypatch):
    """Fewer simulated years for the end-to-end tests, which build whole tables (the rules do not depend on DRAWS)."""
    monkeypatch.setattr(sc, "DRAWS", 2_000)
    return monkeypatch
