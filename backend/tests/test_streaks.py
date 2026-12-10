from datetime import UTC, date, datetime, timedelta

from app.services.streaks import compute_streak

TODAY = date(2026, 6, 30)


def days(*offsets):
    return {TODAY - timedelta(days=n) for n in offsets}


def test_empty_history():
    state = compute_streak(set(), TODAY)
    assert (state.current, state.longest, state.freezes) == (0, 0, 0)


def test_today_not_yet_logged_does_not_break_the_streak():
    state = compute_streak(days(1, 2, 3), TODAY)
    assert state.current == 3 and not state.active_today and not state.just_broken


def test_gap_without_a_freeze_breaks_the_streak():
    state = compute_streak(days(2, 3, 4), TODAY)
    assert state.current == 0 and state.previous == 3 and state.just_broken


def test_old_break_is_not_mentioned():
    assert not compute_streak(days(20, 21), TODAY).just_broken


def test_seven_days_earns_a_freeze_that_covers_a_miss():
    state = compute_streak(days(0, 2, 3, 4, 5, 6, 7, 8), TODAY)  # day 1 missed
    assert state.current == 8
    assert state.freezes == 0 and state.freeze_dates == [TODAY - timedelta(days=1)]


def test_at_most_two_freezes_are_held():
    state = compute_streak(days(*range(30)), TODAY)
    assert state.freezes == 2 and state.current == state.longest == 30


def test_longest_survives_a_break():
    state = compute_streak(days(0, 1, 10, 11, 12, 13), TODAY)
    assert state.current == 2 and state.longest == 4


def test_streak_endpoint_counts_checkins_and_routine(client, alice, db):
    from tests.conftest import shelve

    headers = alice[0]
    client.put("/profile", json={"timezone": "UTC"}, headers=headers)
    today = datetime.now(UTC).date()
    product = shelve(db, alice[1])
    # Face-map-only rows are not a check-in.
    client.put(f"/logs/{today - timedelta(days=3)}/breakouts", json={"breakouts": []}, headers=headers)
    client.put("/logs", json={"local_date": str(today - timedelta(days=2))}, headers=headers)
    client.put(f"/routine/{today - timedelta(days=1)}", json={"pm": [product]}, headers=headers)
    body = client.get("/streak", headers=headers).json()
    assert body["current"] == 2 and body["longest"] == 2 and body["active_today"] is False
