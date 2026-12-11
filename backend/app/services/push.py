"""Web Push: expiry reminders that arrive when the app is closed."""

import json
import logging
from datetime import datetime
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from pywebpush import WebPushException, webpush
from requests import RequestException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import PushSubscription, User
from app.services import reminders

logger = logging.getLogger("punica")

SEND_FROM_HOUR = 9  # local time; nobody wants a skincare nudge at 3am
# Browsers' own push services. Anything else is refused, so a made-up "endpoint" cannot make
# this server send requests to internal or arbitrary addresses.
PUSH_HOSTS = ("fcm.googleapis.com", "android.googleapis.com", "web.push.apple.com", "push.services.mozilla.com",
              "notify.windows.com", "push.apple.com")


class SubscriptionGone(Exception):
    """The browser unsubscribed; forget this subscription."""


class PushFailed(Exception):
    pass


def is_push_endpoint(url: str) -> bool:
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return False
    host = (parts.hostname or "").lower()
    if parts.scheme != "https" or parts.username or parts.password or port not in (None, 443) or "\\" in url:
        return False
    return any(host == allowed or host.endswith(f".{allowed}") for allowed in PUSH_HOSTS)


def send_web_push(subscription: dict, payload: dict) -> None:
    settings = get_settings()
    try:
        webpush(subscription, data=json.dumps(payload), vapid_private_key=settings.vapid_private_key,
                vapid_claims={"sub": settings.vapid_subject}, ttl=24 * 3600, timeout=10)
    except WebPushException as error:
        status = getattr(error.response, "status_code", None)
        if status in (404, 410):
            raise SubscriptionGone from error
        raise PushFailed(f"push service replied {status}") from error
    except (RequestException, ValueError, TypeError) as error:
        raise PushFailed(type(error).__name__) from error


def _deliver(db: Session, subscriptions: list[PushSubscription], payload: dict, sender) -> bool:
    delivered = False
    for subscription in list(subscriptions):
        info = {"endpoint": subscription.endpoint, "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth}}
        try:
            sender(info, payload)
            delivered = True
        except SubscriptionGone:
            db.execute(delete(PushSubscription).where(PushSubscription.id == subscription.id))
            db.commit()
            subscriptions.remove(subscription)
        except PushFailed as error:
            logger.warning("Push not delivered: %s", error)
    return delivered


def send_due_pushes(db: Session, now: datetime, sender=send_web_push) -> int:
    """Send every expiry reminder that is due and not yet announced. `now` must be timezone-aware."""
    users = db.scalars(select(User).where(
        User.reminders_enabled.is_(True), User.id.in_(select(PushSubscription.user_id)))).all()
    sent = 0
    for user in users:
        local = now.astimezone(ZoneInfo(user.timezone))
        if local.hour < SEND_FROM_HOUR:
            continue
        subscriptions = list(db.scalars(select(PushSubscription).where(PushSubscription.user_id == user.id)))
        for reminder in reminders.user_reminders(db, user, local.date()):
            if reminder.kind != "expiry" or not subscriptions or not reminders.claim(db, user.id, reminder.key):
                continue
            payload = {"title": "Punica", "body": reminder.message, "tag": reminder.key, "url": "/shelf"}
            if _deliver(db, subscriptions, payload, sender):
                sent += 1
            else:
                reminders.unclaim(db, user.id, reminder.key)
    return sent
