"""What a user should be reminded about, and making sure each thing is announced once.

`reminders_for` is pure: shelf entries and today's date in, reminders out.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import ReminderState, User, UserProduct
from app.models.common import utcnow
from app.services.products import add_months

SOON_DAYS = 30
VERY_SOON_DAYS = 7
PATCH_TEST_DAYS = 7


@dataclass(frozen=True)
class Reminder:
    key: str
    kind: str  # "expiry" or "patch_test"
    milestone: str
    message: str
    entry_id: int
    days_left: int | None = None


def milestone_for(days_left: int) -> str | None:
    """The most urgent milestone reached, so a late first look sends one message, not three."""
    if days_left < 0:
        return "expired"
    if days_left <= VERY_SOON_DAYS:
        return "7"
    if days_left <= SOON_DAYS:
        return "30"
    return None


def expiry_message(name: str, days_left: int) -> str:
    if days_left < 0:
        return f"Your {name} has expired 🧴 — time to replace it."
    when = {0: "today", 1: "tomorrow"}.get(days_left, f"in {days_left} days")
    return f"Your {name} expires {when} 🧴 — time to finish it or replace it."


def _expiry(entry: UserProduct, today: date) -> Reminder | None:
    if entry.status == "finished" or not entry.opened_on or not entry.expiry_months:
        return None
    expires = add_months(entry.opened_on, entry.expiry_months)
    days_left = (expires - today).days
    milestone = milestone_for(days_left)
    if milestone is None:
        return None
    # The date is part of the key: correcting "opened on" starts the milestones afresh.
    return Reminder(f"expiry:{entry.id}:{expires.isoformat()}:{milestone}", "expiry", milestone,
                    expiry_message(entry.product.name, days_left), entry.id, days_left)


def _patch_test(entry: UserProduct, today: date) -> Reminder | None:
    if entry.status != "active" or not entry.is_patch_test or not entry.started_on:
        return None
    day = (today - entry.started_on).days + 1
    if day < 1:
        return None
    if day > PATCH_TEST_DAYS:
        milestone, message = "done", f"Patch test finished for {entry.product.name} 🌱 — how did your skin take it?"
    else:
        milestone = f"day{day}"
        message = f"Patch test day {day} of {PATCH_TEST_DAYS} for {entry.product.name} 🌱 — any reaction today?"
    return Reminder(f"patch:{entry.id}:{entry.started_on.isoformat()}:{milestone}", "patch_test", milestone,
                    message, entry.id)


def reminders_for(entries: Iterable[UserProduct], today: date) -> list[Reminder]:
    """Most urgent first: expiry by days left, then patch tests."""
    expiring, patching = [], []
    for entry in entries:
        if reminder := _expiry(entry, today):
            expiring.append(reminder)
        if reminder := _patch_test(entry, today):
            patching.append(reminder)
    return sorted(expiring, key=lambda r: r.days_left) + patching


def user_reminders(db: Session, user: User, today: date) -> list[Reminder]:
    entries = db.scalars(select(UserProduct).where(UserProduct.user_id == user.id).order_by(UserProduct.id))
    return reminders_for(entries.unique(), today)


def read_keys(db: Session, user_id: int) -> set[str]:
    return set(db.scalars(select(ReminderState.key).where(
        ReminderState.user_id == user_id, ReminderState.read_at.is_not(None))))


def _ensure_state(db: Session, user_id: int, key: str) -> None:
    if db.scalar(select(ReminderState.id).where(ReminderState.user_id == user_id, ReminderState.key == key)):
        return
    try:
        with db.begin_nested():
            db.add(ReminderState(user_id=user_id, key=key))
    except IntegrityError:
        pass  # another request created it first


def mark_read(db: Session, user_id: int, keys: Iterable[str]) -> None:
    for key in keys:
        _ensure_state(db, user_id, key)
        db.execute(update(ReminderState).where(
            ReminderState.user_id == user_id, ReminderState.key == key, ReminderState.read_at.is_(None)
        ).values(read_at=utcnow()))
    db.commit()


def claim(db: Session, user_id: int, key: str) -> bool:
    """True for exactly one caller: whoever may send the notification for this milestone."""
    _ensure_state(db, user_id, key)
    result = db.execute(update(ReminderState).where(
        ReminderState.user_id == user_id, ReminderState.key == key, ReminderState.notified_at.is_(None)
    ).values(notified_at=utcnow()))
    db.commit()
    return result.rowcount == 1


def unclaim(db: Session, user_id: int, key: str) -> None:
    """Sending failed, so try again later."""
    db.execute(update(ReminderState).where(ReminderState.user_id == user_id, ReminderState.key == key)
               .values(notified_at=None))
    db.commit()
