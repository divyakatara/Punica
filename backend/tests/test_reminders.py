from datetime import UTC, date, datetime, timedelta

import pytest

from app.config import Settings
from app.models import Product, PushSubscription, ReminderState, User, UserProduct
from app.routes import reminders as routes
from app.scheduler import start_scheduler
from app.services import push
from app.services.products import add_months
from app.services.reminders import claim, expiry_message, milestone_for, reminders_for
from scripts.generate_vapid_keys import generate

TODAY = date(2026, 6, 15)
ENDPOINT = "https://fcm.googleapis.com/fcm/send/abc123"
KEYS = {"p256dh": "B" * 87, "auth": "a" * 22}


def entry(entry_id=1, expires_in=None, name="Micellar Water", status="active", patch_day=None):
    item = UserProduct(id=entry_id, status=status, product=Product(name=name),
                       is_patch_test=patch_day is not None)
    if expires_in is not None:
        expires = TODAY + timedelta(days=expires_in)
        item.opened_on, item.expiry_months = add_months(expires, -12), 12
    if patch_day is not None:
        item.started_on = TODAY - timedelta(days=patch_day - 1)
    return item


@pytest.mark.parametrize("days,expected", [
    (31, None), (30, "30"), (8, "30"), (7, "7"), (1, "7"), (0, "7"), (-1, "expired"), (-400, "expired")])
def test_milestones(days, expected):
    assert milestone_for(days) == expected


def test_copy():
    assert expiry_message("Micellar Water", 7) == (
        "Your Micellar Water expires in 7 days 🧴 — time to finish it or replace it.")
    assert "expires today" in expiry_message("X", 0) and "tomorrow" in expiry_message("X", 1)
    assert "has expired" in expiry_message("X", -3)


def test_expiry_date_is_months_after_opening():
    item = UserProduct(id=1, status="active", product=Product(name="X"), is_patch_test=False,
                       opened_on=date(2026, 1, 31), expiry_months=1)
    (reminder,) = reminders_for([item], date(2026, 2, 21))
    assert reminder.days_left == 7 and reminder.key == "expiry:1:2026-02-28:7"


def test_which_entries_remind():
    items = [entry(1, 20), entry(2, -2), entry(3, 5, status="paused"), entry(4, 5, status="finished"),
             entry(5, 90), entry(6)]
    assert [r.entry_id for r in reminders_for(items, TODAY)] == [2, 3, 1]


def test_patch_test_days():
    assert reminders_for([entry(patch_day=1)], TODAY)[0].milestone == "day1"
    assert "day 3 of 7" in reminders_for([entry(patch_day=3)], TODAY)[0].message
    assert reminders_for([entry(patch_day=12)], TODAY)[0].milestone == "done"
    assert reminders_for([entry(patch_day=3, status="paused")], TODAY) == []


def shelve_expiring(db, user_id, days=5, name="Micellar Water"):
    product = Product(name=name, source="manual", contributed_by=user_id)
    db.add(product)
    db.flush()
    expires = datetime.now(UTC).date() + timedelta(days=days)
    db.add(UserProduct(user_id=user_id, product_id=product.id, opened_on=add_months(expires, -12), expiry_months=12))
    db.commit()


def prepare(client, db, user, **profile):
    headers, user_id = user
    client.put("/profile", json={"timezone": "UTC", **profile}, headers=headers)
    shelve_expiring(db, user_id)
    return headers, user_id


def test_bell_lists_and_marks_read(client, alice, bob, db):
    headers, _ = prepare(client, db, alice)
    body = client.get("/reminders", headers=headers).json()
    assert body["unread"] == 1 and body["items"][0]["milestone"] == "7"
    key = body["items"][0]["key"]
    assert client.post("/reminders/read", json={"keys": [key, "made-up"]}, headers=headers).status_code == 204
    assert client.get("/reminders", headers=headers).json()["unread"] == 0
    assert db.query(ReminderState).count() == 1  # the made-up key was not stored
    assert client.get("/reminders", headers=bob[0]).json() == {"items": [], "unread": 0}


def test_each_milestone_is_claimed_once_and_only_when_switched_on(client, alice, db):
    headers, _ = prepare(client, db, alice)
    assert client.post("/reminders/claim", headers=headers).json() == []
    client.put("/profile", json={"reminders_enabled": True}, headers=headers)
    assert len(client.post("/reminders/claim", headers=headers).json()) == 1
    assert client.post("/reminders/claim", headers=headers).json() == []


def test_claim_is_per_key(db, client, alice):
    _, user_id = alice
    assert claim(db, user_id, "k") is True and claim(db, user_id, "k") is False


def test_subscriptions_only_accept_real_push_services(client, alice, db):
    headers, _ = alice
    for bad in ("http://fcm.googleapis.com/x", "https://127.0.0.1/x", "https://evil.com/fcm.googleapis.com",
                "https://fcm.googleapis.com.evil.com/x", "https://user@fcm.googleapis.com/x",
                "https://fcm.googleapis.com:8000/x", "https://evil.com\\@fcm.googleapis.com/x",
                "https://fcm.googleapis.com:abc/x"):
        response = client.post("/push/subscriptions", json={"endpoint": bad, "keys": KEYS}, headers=headers)
        assert response.status_code == 422, bad
    for good in (ENDPOINT, "https://updates.push.services.mozilla.com/wpush/v2/x",
                 "https://wns2-sg2p.notify.windows.com/w/?token=x", "https://web.push.apple.com/abc"):
        assert push.is_push_endpoint(good), good
    assert db.query(PushSubscription).count() == 0


def test_a_browser_belongs_to_whoever_subscribed_last(client, alice, bob, db):
    body = {"endpoint": ENDPOINT, "keys": KEYS}
    assert client.post("/push/subscriptions", json=body, headers=alice[0]).status_code == 204
    client.post("/push/subscriptions", json=body, headers=bob[0])
    assert db.query(PushSubscription).one().user_id == bob[1]
    client.post("/push/unsubscribe", json={"endpoint": ENDPOINT}, headers=alice[0])
    assert db.query(PushSubscription).count() == 1  # not hers to remove
    client.post("/push/unsubscribe", json={"endpoint": ENDPOINT}, headers=bob[0])
    assert db.query(PushSubscription).count() == 0


def test_push_key_depends_on_configuration(client, alice, monkeypatch):
    assert client.get("/push/key", headers=alice[0]).json() == {"enabled": False, "public_key": None}
    configured = Settings(vapid_public_key="pub", vapid_private_key="priv", vapid_subject="mailto:a@example.com")
    monkeypatch.setattr(routes, "get_settings", lambda: configured)
    assert client.get("/push/key", headers=alice[0]).json() == {"enabled": True, "public_key": "pub"}


def subscribed_user(client, db, alice):
    headers, user_id = prepare(client, db, alice, reminders_enabled=True)
    client.post("/push/subscriptions", json={"endpoint": ENDPOINT, "keys": KEYS}, headers=headers)
    return db.get(User, user_id)


def at(hour):
    return datetime.now(UTC).replace(hour=hour, minute=0)


def test_scheduled_push_waits_for_morning_and_sends_once(client, alice, db):
    subscribed_user(client, db, alice)
    sent = []
    sender = lambda subscription, payload: sent.append((subscription, payload))  # noqa: E731
    assert push.send_due_pushes(db, at(6), sender) == 0
    assert push.send_due_pushes(db, at(10), sender) == 1
    assert push.send_due_pushes(db, at(11), sender) == 0
    ((subscription, payload),) = sent
    assert subscription == {"endpoint": ENDPOINT, "keys": KEYS}
    assert payload["body"].startswith("Your Micellar Water expires in ") and payload["url"] == "/shelf"


def test_failed_push_is_retried_later(client, alice, db):
    subscribed_user(client, db, alice)

    def broken(*_):
        raise push.PushFailed("503")

    assert push.send_due_pushes(db, at(10), broken) == 0
    assert push.send_due_pushes(db, at(11), lambda *_: None) == 1


def test_expired_subscription_is_removed_and_the_notice_kept(client, alice, db):
    user = subscribed_user(client, db, alice)

    def gone(*_):
        raise push.SubscriptionGone

    assert push.send_due_pushes(db, at(10), gone) == 0
    assert db.query(PushSubscription).count() == 0
    assert client.post("/reminders/claim", headers=alice[0]).json(), "the open app can still show it"
    assert user.reminders_enabled


def test_scheduler_only_starts_when_push_is_set_up():
    assert start_scheduler(Settings(vapid_public_key="", vapid_private_key="", scheduler_enabled=True)) is None
    configured = dict(vapid_public_key="p", vapid_private_key="k", vapid_subject="mailto:a@example.com")
    assert start_scheduler(Settings(**configured, scheduler_enabled=False)) is None
    scheduler = start_scheduler(Settings(**configured, scheduler_enabled=True))
    assert len(scheduler.get_jobs()) == 1
    scheduler.shutdown(wait=False)


def test_generated_keys_work_with_pywebpush():
    public, private = generate()
    from py_vapid import Vapid

    headers = Vapid.from_string(private).sign({"sub": "mailto:a@example.com", "aud": "https://fcm.googleapis.com"})
    assert public in headers["Authorization"]


@pytest.mark.parametrize("status,error", [(201, None), (410, push.SubscriptionGone), (500, push.PushFailed)])
def test_real_sender_encrypts_signs_and_maps_replies(monkeypatch, status, error):
    """Only the HTTP request is faked, so a wrong argument to pywebpush would show here."""
    import base64

    import requests

    public, private = generate()
    browser_key, _ = generate()
    settings = Settings(vapid_public_key=public, vapid_private_key=private, vapid_subject="mailto:a@example.com")
    monkeypatch.setattr(push, "get_settings", lambda: settings)
    calls = []

    def fake_post(url, data=None, headers=None, **kwargs):
        calls.append((url, data, {k.lower(): v for k, v in headers.items()}))
        reply = requests.Response()
        reply.status_code = status
        return reply

    monkeypatch.setattr(requests, "post", fake_post)
    auth = base64.urlsafe_b64encode(b"0123456789abcdef").rstrip(b"=").decode()
    subscription = {"endpoint": ENDPOINT, "keys": {"p256dh": browser_key, "auth": auth}}
    if error:
        with pytest.raises(error):
            push.send_web_push(subscription, {"body": "secret product name"})
    else:
        push.send_web_push(subscription, {"body": "secret product name"})
    ((url, data, headers),) = calls
    assert url == ENDPOINT and b"secret product name" not in data and public in headers["authorization"]
