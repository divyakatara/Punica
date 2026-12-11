from fastapi import APIRouter
from sqlalchemy import delete, select

from app.config import get_settings
from app.deps import CurrentUser, DbSession, local_today
from app.errors import ApiError
from app.models import PushSubscription
from app.schemas.reminders import (
    PushKeyOut, ReadIn, ReminderOut, RemindersOut, SubscriptionIn, UnsubscribeIn)
from app.services import push, reminders

router = APIRouter(tags=["reminders"])
MAX_DEVICES = 10


@router.get("/reminders", response_model=RemindersOut)
def list_reminders(user: CurrentUser, db: DbSession):
    seen = reminders.read_keys(db, user.id)
    items = [ReminderOut.model_validate(r) for r in reminders.user_reminders(db, user, local_today(user))]
    for item in items:
        item.read = item.key in seen
    return RemindersOut(items=items, unread=sum(not item.read for item in items))


@router.post("/reminders/read", status_code=204)
def mark_read(body: ReadIn, user: CurrentUser, db: DbSession):
    # Only keys that are current reminders for this user, so nothing else can be stored.
    current = {r.key for r in reminders.user_reminders(db, user, local_today(user))}
    reminders.mark_read(db, user.id, current & set(body.keys))


@router.post("/reminders/claim", response_model=list[ReminderOut])
def claim_for_notification(user: CurrentUser, db: DbSession):
    """For the open app: the expiry notices it should show now. Each is handed out once."""
    if not user.reminders_enabled:
        return []
    due = [r for r in reminders.user_reminders(db, user, local_today(user)) if r.kind == "expiry"]
    return [ReminderOut.model_validate(r) for r in due if reminders.claim(db, user.id, r.key)]


@router.get("/push/key", response_model=PushKeyOut)
def push_key(user: CurrentUser):
    settings = get_settings()
    return PushKeyOut(enabled=settings.push_configured,
                      public_key=settings.vapid_public_key if settings.push_configured else None)


@router.post("/push/subscriptions", status_code=204)
def subscribe(body: SubscriptionIn, user: CurrentUser, db: DbSession):
    if not push.is_push_endpoint(body.endpoint):
        raise ApiError(422, "invalid_endpoint", "That isn't a browser push address.")
    subscription = db.scalar(select(PushSubscription).where(PushSubscription.endpoint == body.endpoint))
    if subscription is None:
        subscription = PushSubscription(endpoint=body.endpoint)
        db.add(subscription)
    # A browser belongs to whoever is signed in on it now.
    subscription.user_id, subscription.p256dh, subscription.auth = user.id, body.keys.p256dh, body.keys.auth
    db.flush()
    stale = db.scalars(select(PushSubscription.id).where(PushSubscription.user_id == user.id)
                       .order_by(PushSubscription.id.desc()).offset(MAX_DEVICES)).all()
    if stale:
        db.execute(delete(PushSubscription).where(PushSubscription.id.in_(stale)))
    db.commit()


@router.post("/push/unsubscribe", status_code=204)
def unsubscribe(body: UnsubscribeIn, user: CurrentUser, db: DbSession):
    db.execute(delete(PushSubscription).where(
        PushSubscription.endpoint == body.endpoint, PushSubscription.user_id == user.id))
    db.commit()
