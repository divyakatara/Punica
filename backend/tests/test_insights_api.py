from datetime import timedelta

from sqlalchemy.exc import IntegrityError

from app.models import DailyLog, RoutineEvent, TriggerFinding
from app.models.common import utcnow
from app.services.triggers import store
from tests.conftest import shelve

CREAM_DAYS = {t for t in range(60) if (t * 7) % 11 < 3}


def seed_history(db, user_id, flare_after_cream=True, n_days=60):
    cream, cleanser = shelve(db, user_id, "Night Cream"), shelve(db, user_id, "Cleanser")
    today = utcnow().date()
    for t in range(n_days):
        day = today - timedelta(days=n_days - 1 - t)
        flare = flare_after_cream and t - 2 in CREAM_DAYS
        db.add(DailyLog(user_id=user_id, local_date=day, breakout_count=3 if flare else 0, irritation=0))
        for product in [cleanser] + ([cream] if t in CREAM_DAYS else []):
            db.add(RoutineEvent(user_id=user_id, local_date=day, slot="pm", product_id=product))
    db.commit()
    return cream


def test_new_user_is_not_ready(client, alice):
    headers, _ = alice
    body = client.post("/insights/recompute", headers=headers).json()
    assert body == {"ready": False, "logged_days": 0, "days_needed": 14, "flare_days": 0,
                    "computed_at": None, "triggers": [], "helpers": []}


def test_requires_login(client):
    assert client.get("/insights/triggers").status_code == 401
    assert client.post("/insights/recompute").status_code == 401


def test_recompute_stores_ranked_suspects(client, alice, db):
    headers, user_id = alice
    seed_history(db, user_id)
    assert client.get("/insights/triggers", headers=headers).json()["triggers"] == []  # not computed yet

    body = client.post("/insights/recompute", headers=headers).json()
    top = body["triggers"][0]
    assert (top["label"], top["lag_days"], top["confidence"], top["status"]) == ("Night Cream", 2, "high", "suspect")
    assert "2 days after using Night Cream" in top["sentence"]
    assert top["risk_ratio_low"] <= top["risk_ratio"] <= top["risk_ratio_high"]
    assert client.get("/insights/triggers", headers=headers).json()["triggers"][0]["id"] == top["id"]


def feedback(client, headers, finding_id, verdict):
    return client.post(f"/insights/triggers/{finding_id}/feedback", json={"verdict": verdict}, headers=headers)


def test_dismissed_stays_hidden_after_recompute(client, alice, db):
    headers, user_id = alice
    seed_history(db, user_id)
    top = client.post("/insights/recompute", headers=headers).json()["triggers"][0]
    assert feedback(client, headers, top["id"], "dismissed").status_code == 200
    after = client.post("/insights/recompute", headers=headers).json()
    assert top["id"] not in [f["id"] for f in after["triggers"]]


def test_confirmed_stays_pinned_even_when_no_longer_detected(client, alice, db):
    headers, user_id = alice
    seed_history(db, user_id)
    top = client.post("/insights/recompute", headers=headers).json()["triggers"][0]
    feedback(client, headers, top["id"], "confirmed")
    for log in db.query(DailyLog).filter_by(user_id=user_id):
        log.breakout_count = 0
    db.commit()
    after = client.post("/insights/recompute", headers=headers).json()
    assert [(f["id"], f["status"], f["is_current"]) for f in after["triggers"]] == [(top["id"], "confirmed", False)]


def test_findings_are_private(client, alice, bob, db):
    headers, user_id = alice
    seed_history(db, user_id)
    top = client.post("/insights/recompute", headers=headers).json()["triggers"][0]
    assert feedback(client, bob[0], top["id"], "dismissed").status_code == 404
    assert client.get("/insights/triggers", headers=bob[0]).json()["triggers"] == []
    assert db.get(TriggerFinding, top["id"]).status == "suspect"


def test_demo_user_shows_both_planted_patterns(client, db):
    from scripts.seed_demo_user import EMAIL, PASSWORD, seed_demo

    seed_demo(db)
    seed_demo(db)  # re-running replaces the account
    token = client.post("/auth/login", json={"email": EMAIL, "password": PASSWORD}).json()["access_token"]
    body = client.get("/insights/triggers", headers={"Authorization": f"Bearer {token}"}).json()
    assert {(f["label"], f["lag_days"]) for f in body["triggers"]} >= {("Cocoa Night Cream", 2), ("eating dairy", 1)}


def test_recompute_survives_a_simultaneous_insert(client, alice, db, session_factory, monkeypatch):
    headers, user_id = alice
    seed_history(db, user_id)
    real_save, calls = store._save, []

    def save_after_a_rival(session, uid, analysis):
        if not calls:
            calls.append(1)
            with session_factory() as other:
                real_save(other, uid, analysis)
            raise IntegrityError("insert", {}, Exception("UNIQUE constraint failed"))
        real_save(session, uid, analysis)

    monkeypatch.setattr(store, "_save", save_after_a_rival)
    response = client.post("/insights/recompute", headers=headers)
    assert response.status_code == 200 and response.json()["triggers"][0]["label"] == "Night Cream"
