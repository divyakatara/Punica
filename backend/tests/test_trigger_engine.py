"""The engine on hand-built histories where the right answer is known."""

from datetime import date, timedelta

import numpy as np
import pytest

from app.services.triggers import Config, DayRecord, History, ProductInfo, analyze
from app.services.triggers.evaluate import engine_method, evaluate
from app.services.triggers.evidence import sentence
from app.services.triggers.features import lagged
from app.services.triggers.outcome import flare_labels
from app.services.triggers.screening import benjamini_hochberg, prob_greater
from app.services.triggers.simulate import product_info, simulate_users

START = date(2026, 1, 1)
NAN = np.nan


def history(n_days, used, flare_on, products=None, **extra):
    """`used(t)` gives product ids for day t; `flare_on(t)` says whether day t is a flare."""
    products = products or [product_info(1, "Night Cream", "theobroma cacao seed butter, glycerin"),
                            product_info(2, "Cleanser", "glycerin, panthenol")]
    days = [DayRecord(date=START + timedelta(days=t), breakout_count=3 if flare_on(t) else 0,
                      irritation=0, skin_score=2 if flare_on(t) else 4, products=frozenset(used(t)),
                      **{k: f(t) for k, f in extra.items()})
            for t in range(n_days)]
    return History(days, {p.id: p for p in products})


CREAM_DAYS = {t for t in range(60) if (t * 7) % 11 < 3}  # irregular, about 27% of days


def cream_history(lag=2, n_days=60):
    return history(n_days, lambda t: {1, 2} if t in CREAM_DAYS else {2}, lambda t: t - lag in CREAM_DAYS)


# --- outcome -----------------------------------------------------------------------------

def test_flare_is_relative_to_personal_baseline():
    days = [DayRecord(date=START + timedelta(days=i), breakout_count=2) for i in range(10)]
    days.append(DayRecord(date=START + timedelta(days=10), breakout_count=3))
    labels = flare_labels(days)
    assert labels[:10].sum() == 0 and labels[10] == 1


def test_irritation_and_score_drop_count_as_flares():
    days = [DayRecord(date=START + timedelta(days=i), skin_score=4, irritation=0) for i in range(5)]
    days += [DayRecord(date=START + timedelta(days=5), irritation=2),
             DayRecord(date=START + timedelta(days=6), skin_score=2)]
    assert flare_labels(days)[5:].tolist() == [1, 1]


def test_low_score_that_is_normal_for_someone_is_not_a_flare():
    days = [DayRecord(date=START + timedelta(days=i), skin_score=2) for i in range(8)]
    assert flare_labels(days).sum() == 0


def test_unlogged_days_are_unknown_not_clear():
    labels = flare_labels([None, DayRecord(date=START)])
    assert np.isnan(labels).all()


# --- features and statistics -------------------------------------------------------------

def test_lags_shift_exposure_forward():
    values = np.array([1, 0, 0, 0, NAN])
    assert np.array_equal(lagged(values, 1), [NAN, 1, 0, 0, 0], equal_nan=True)
    assert np.array_equal(lagged(values, 3), [NAN, NAN, NAN, 1, 0], equal_nan=True)


def test_any_window_needs_two_known_days_to_say_no():
    values = np.array([NAN, NAN, 0, 0, 1, NAN])
    assert np.array_equal(lagged(values, 0), [NAN, NAN, NAN, NAN, 0, 1], equal_nan=True)


def test_prob_greater_matches_sampling():
    rng = np.random.default_rng(1)
    expected = np.mean(rng.beta(4, 6, 200_000) > rng.beta(2, 20, 200_000))
    assert prob_greater(4, 6, 2, 20)[0] == pytest.approx(expected, abs=0.005)
    assert prob_greater(3, 7, 3, 7)[0] == pytest.approx(0.5, abs=0.005)


def test_benjamini_hochberg():
    p = np.array([0.001, 0.8, 0.012, 0.04, 0.5])
    assert benjamini_hochberg(p, 0.05).tolist() == [True, False, True, False, False]
    assert benjamini_hochberg(np.array([]), 0.1).tolist() == []


# --- engine ------------------------------------------------------------------------------

def test_needs_fourteen_logged_days():
    result = analyze(cream_history(n_days=13))
    assert not result.ready and result.logged_days == 13 and result.triggers == []
    assert analyze(History([])).logged_days == 0


def test_finds_a_planted_trigger_at_the_right_lag():
    top = analyze(cream_history(lag=2)).triggers[0]
    assert (top.factor.type, top.factor.label, top.lag_days, top.confidence) == ("product", "Night Cream", 2, "high")
    assert top.exposed_flares == top.total_flares
    assert "2 days after using Night Cream" in sentence(top)
    assert len(top.timeline) == 60 and any(d["exposed"] for d in top.timeline)


def test_ingredients_that_always_travel_together_are_reported_once():
    top = analyze(cream_history()).triggers[0]
    aliases = {(f.type, f.key) for f in top.aliases}
    assert ("ingredient", "theobroma cacao seed butter") in aliases
    assert ("class", "comedogenic") in aliases
    assert ("ingredient", "glycerin") not in aliases  # it is also in the daily cleanser


def test_a_suspect_is_never_also_listed_as_a_helper():
    result = analyze(cream_history(lag=2))
    assert not {f.factor for f in result.triggers} & {f.factor for f in result.helpers}


def test_something_used_every_day_cannot_be_blamed():
    result = analyze(history(40, lambda t: {1, 2}, lambda t: t % 5 == 0))
    assert result.triggers == []


def test_missing_routine_days_are_not_treated_as_unused():
    base = cream_history()
    for day in base.days[::3]:
        day.products = None
    top = analyze(base).triggers[0]
    assert top.exposed_days + top.unexposed_days < 45
    assert all(d["exposed"] is None for d in top.timeline[::3])


def test_lifestyle_trigger():
    stressed = {t for t in range(60) if (t * 5) % 13 < 3}
    result = analyze(history(60, lambda t: {2}, lambda t: t - 1 in stressed, stress=lambda t: 5 if t in stressed else 2))
    assert (result.triggers[0].factor.key, result.triggers[0].lag_days) == ("stress_high", 1)


def test_helper_is_reported_separately():
    protective = {t for t in range(60) if (t * 7) % 10 < 5}
    result = analyze(history(60, lambda t: {1} if t in protective else {2},
                             lambda t: t - 1 not in protective and t % 3 != 0,
                             products=[product_info(1, "Azelaic Cream", "azelaic acid"),
                                       ProductInfo(2, "Plain Lotion")]))
    assert any(f.factor.label == "Azelaic Cream" and f.kind == "helper" for f in result.helpers)


@pytest.mark.parametrize("flare_on", [lambda t: False, lambda t: True])
def test_no_contrast_means_no_findings(flare_on):
    base = history(30, lambda t: {1} if t % 3 == 0 else {2}, flare_on)
    result = analyze(base)
    assert result.ready and result.triggers == [] and result.helpers == []


def test_results_are_deterministic():
    first, second = analyze(cream_history()), analyze(cream_history())
    assert first == second


def test_adjustment_can_be_switched_off():
    top = analyze(cream_history(), Config(adjust=False)).triggers[0]
    assert top.adjusted_odds_ratio is None


# --- simulator ---------------------------------------------------------------------------

def test_simulator_is_reproducible_and_shaped_as_documented():
    users, again = simulate_users(20, seed=3), simulate_users(20, seed=3)
    assert [u.planted for u in users] == [u.planted for u in again]
    for user in users:
        assert 5 <= len(user.history.products) <= 10
        assert 0 <= len(user.planted) <= 3
        assert 60 <= user.n_days <= 90
    missed = 1 - sum(len(u.history.days) for u in users) / (20 * 90)
    assert 0.15 < missed < 0.25


def test_engine_beats_chance_on_simulated_users():
    scores = evaluate(simulate_users(40, seed=5), engine_method())
    assert scores.precision > 0.25 and scores.recall > 0.1
