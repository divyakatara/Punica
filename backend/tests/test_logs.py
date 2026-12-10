from datetime import date, timedelta

from sqlalchemy import func, select

from app.models import DailyLog
from tests.conftest import shelve

DAY = (date.today() - timedelta(days=2)).isoformat()


def test_upsert_keeps_one_log_per_day(client, alice, db):
    headers = alice[0]
    first = client.put("/logs", json={"local_date": DAY, "skin_score": 4, "alcohol": False}, headers=headers)
    assert first.status_code == 200
    second = client.put("/logs", json={"local_date": DAY, "stress": 5}, headers=headers).json()
    assert db.scalar(select(func.count()).select_from(DailyLog)) == 1
    # A PUT is the whole check-in: values not sent become "not logged", not "no".
    assert second["stress"] == 5 and second["skin_score"] is None and second["alcohol"] is None


def test_unlogged_differs_from_no(client, alice):
    headers = alice[0]
    saved = client.put("/logs", json={"local_date": DAY, "exercise": False, "mood": []}, headers=headers).json()
    assert saved["exercise"] is False and saved["alcohol"] is None
    assert saved["mood"] == [] and saved["digestion"] is None and saved["breakout_count"] is None


def test_log_validation(client, alice):
    headers = alice[0]
    future = (date.today() + timedelta(days=5)).isoformat()
    for body in [
        {"local_date": DAY, "skin_score": 9},
        {"local_date": DAY, "sleep_hours": -1},
        {"local_date": DAY, "cycle_phase": "waxing"},
        {"local_date": DAY, "unknown_field": 1},
        {"local_date": DAY, "food": {"breakfast": ["a", "list"]}},
        {"local_date": "not-a-date"},
        {"local_date": future},
        {},
    ]:
        response = client.put("/logs", json=body, headers=headers)
        assert response.status_code == 422, body
        assert "error" in response.json()


def test_breakouts_replace_and_set_count(client, alice):
    headers = alice[0]
    spots = [{"zone": "chin", "severity": 2, "type": "papule"}, {"zone": "nose", "severity": 1}]
    saved = client.put(f"/logs/{DAY}/breakouts", json={"breakouts": spots}, headers=headers).json()
    assert saved["breakout_count"] == 2 and saved["checked_in_at"] is None
    # A later check-in without a count keeps the face map's count.
    log = client.put("/logs", json={"local_date": DAY, "skin_score": 2}, headers=headers).json()
    assert log["breakout_count"] == 2 and len(log["breakouts"]) == 2
    cleared = client.put(f"/logs/{DAY}/breakouts", json={"breakouts": []}, headers=headers).json()
    assert cleared["breakout_count"] == 0 and cleared["breakouts"] == []
    bad = {"breakouts": [{"zone": "elbow", "severity": 1}]}
    assert client.put(f"/logs/{DAY}/breakouts", json=bad, headers=headers).status_code == 422


def test_users_cannot_see_or_change_each_others_data(client, alice, bob, db):
    product = shelve(db, alice[1])
    client.put("/logs", json={"local_date": DAY, "notes": "private"}, headers=alice[0])
    client.put(f"/routine/{DAY}", json={"am": [product]}, headers=alice[0])

    assert client.get("/logs", headers=bob[0]).json() == []
    assert client.get(f"/logs/{DAY}/breakouts", headers=bob[0]).status_code == 404
    assert client.get(f"/routine/{DAY}", headers=bob[0]).json()["am"] == []
    assert client.put(f"/routine/{DAY}", json={"pm": [product]}, headers=bob[0]).status_code == 404
    # Bob writing the same date creates his own row and leaves Alice's alone.
    client.put("/logs", json={"local_date": DAY, "notes": "bob"}, headers=bob[0])
    assert client.get("/logs", headers=alice[0]).json()[0]["notes"] == "private"


def test_routine_replaces_the_day(client, alice, db):
    headers = alice[0]
    one, two = shelve(db, alice[1], "One"), shelve(db, alice[1], "Two")
    saved = client.put(f"/routine/{DAY}", json={"am": [one, one, two], "pm": [two]}, headers=headers).json()
    assert saved["am"] == [one, two] and saved["pm"] == [two]
    saved = client.put(f"/routine/{DAY}", json={"am": [], "pm": [one]}, headers=headers).json()
    assert saved["am"] == [] and saved["pm"] == [one]


def test_errors_never_leak_internals(client, alice, monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("secret connection string")

    monkeypatch.setattr("app.routes.logs.get_or_create_log", boom)
    response = client.put("/logs", json={"local_date": DAY}, headers=alice[0])
    assert response.status_code == 500
    assert "secret" not in response.text
