"""Awkward but realistic histories."""

from datetime import timedelta

from app.models import Breakout, DailyLog, RoutineEvent, UserProduct
from app.models.common import utcnow
from app.services.triggers import DayRecord, History, analyze, store
from app.services.triggers.simulate import product_info
from tests.conftest import shelve
from tests.test_trigger_engine import CREAM_DAYS, START, cream_history, history


def test_day_order_does_not_matter():
    ordered = cream_history()
    shuffled = History(ordered.days[::-1], ordered.products)
    assert analyze(shuffled) == analyze(ordered)


def test_a_long_gap_in_logging_is_just_unknown():
    base = cream_history()
    old = [DayRecord(date=START - timedelta(days=200 - i), breakout_count=0, irritation=0) for i in range(5)]
    result = analyze(History(old + base.days, base.products))
    assert result.logged_days == 65 and result.triggers[0].factor.label == "Night Cream"
    assert len(result.triggers[0].timeline) == 60  # only the recent stretch is drawn


def test_lifestyle_only_without_any_products():
    drank = {t for t in range(60) if (t * 5) % 13 < 3}
    days = [DayRecord(date=START + timedelta(days=t), breakout_count=3 if t - 2 in drank else 0,
                      alcohol=t in drank) for t in range(60)]
    top = analyze(History(days)).triggers[0]
    assert (top.factor.key, top.lag_days) == ("alcohol", 2)


def test_routine_logged_but_skin_never_logged():
    days = [DayRecord(date=START + timedelta(days=t), products=frozenset({1})) for t in range(30)]
    result = analyze(History(days, {1: product_info(1, "Cream", "glycerin")}))
    assert (result.ready, result.logged_days) == (False, 0)


def test_product_introduced_halfway_through():
    new = {t for t in range(30, 60) if t % 4 == 0}
    result = analyze(history(60, lambda t: {1, 2} if t in new else {2}, lambda t: t - 1 in new))
    assert (result.triggers[0].factor.label, result.triggers[0].lag_days) == ("Night Cream", 1)


def test_two_triggers_are_both_found():
    dairy = {t for t in range(60) if (t * 3) % 13 < 3}
    result = analyze(history(60, lambda t: {1, 2} if t in CREAM_DAYS else {2},
                             lambda t: t - 2 in CREAM_DAYS or t - 1 in dairy,
                             food_tags=lambda t: frozenset({"dairy"} if t in dairy else ())))
    found = {(f.factor.label, f.lag_days) for f in result.triggers}
    assert {("Night Cream", 2), ("eating dairy", 1)} <= found


def test_unknown_cycle_phase_is_not_counted_as_another_phase():
    result = analyze(history(30, lambda t: {2}, lambda t: t % 4 == 0, cycle_phase=lambda t: "unknown"))
    assert not [f for f in result.triggers + result.helpers if f.factor.key.startswith("cycle:")]


def test_database_history_keeps_removed_products_and_counts_face_map_spots(client, alice, db):
    headers, user_id = alice
    product_id = shelve(db, user_id, "Old Cream")
    today = utcnow().date()
    db.add(RoutineEvent(user_id=user_id, local_date=today - timedelta(days=1), slot="pm", product_id=product_id))
    db.add(DailyLog(user_id=user_id, local_date=today, breakouts=[Breakout(zone="chin", severity=2, type="papule")]))
    db.query(UserProduct).filter_by(user_id=user_id).delete()
    db.commit()

    loaded = store.load_history(db, user_id, today)
    by_date = {d.date: d for d in loaded.days}
    assert loaded.products[product_id].name == "Old Cream"
    assert by_date[today].breakout_count == 1 and by_date[today].products is None
    assert by_date[today - timedelta(days=1)].breakout_count is None


def test_database_history_ignores_future_and_ancient_entries(client, alice, db):
    _, user_id = alice
    today = utcnow().date()
    for offset in (1, 0, -400):
        db.add(DailyLog(user_id=user_id, local_date=today + timedelta(days=offset), breakout_count=1))
    db.commit()
    assert [d.date for d in store.load_history(db, user_id, today).days] == [today]
