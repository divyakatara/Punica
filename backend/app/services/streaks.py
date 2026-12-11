"""Streaks are derived from history, so editing a past day can never leave them stale.

A day counts if the user saved a check-in or logged any routine slot. Every 7th day of a
streak earns a freeze (at most 2 held). A freeze is spent automatically on a missed day.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import DailyLog, RoutineEvent, StreakFreeze, User

FREEZE_EVERY = 7
MAX_FREEZES = 2


@dataclass
class StreakState:
    current: int = 0
    longest: int = 0
    freezes: int = 0
    active_today: bool = False
    just_broken: bool = False
    previous: int = 0
    freeze_dates: list[date] = field(default_factory=list)


def compute_streak(active_days: set[date], today: date) -> StreakState:
    """Pure replay of a user's history up to `today`."""
    state = StreakState(active_today=today in active_days)
    past = [day for day in active_days if day <= today]
    if not past:
        return state

    day, broke_on = min(past), None
    while day <= today:
        if day in active_days:
            state.current += 1
            broke_on = None
            if state.current % FREEZE_EVERY == 0:
                state.freezes = min(MAX_FREEZES, state.freezes + 1)
        elif day < today and state.current:  # today is never "missed" until it ends
            if state.freezes:
                state.freezes -= 1
                state.freeze_dates.append(day)
            else:
                state.previous, broke_on = state.current, day
                state.current = 0
        state.longest = max(state.longest, state.current)
        day += timedelta(days=1)

    # Mention a break only while it is fresh.
    state.just_broken = broke_on is not None and (today - broke_on).days <= 3 and state.current == 0
    return state


def active_days(db: Session, user_id: int) -> set[date]:
    checked_in = select(DailyLog.local_date).where(
        DailyLog.user_id == user_id, DailyLog.checked_in_at.is_not(None)
    )
    used = select(RoutineEvent.local_date).where(RoutineEvent.user_id == user_id).distinct()
    return set(db.scalars(checked_in)) | set(db.scalars(used))


def refresh_streak(db: Session, user: User, today: date) -> StreakState:
    """Compute the streak and keep the stored freeze records in step with it."""
    state = compute_streak(active_days(db, user.id), today)
    stored = set(db.scalars(select(StreakFreeze.local_date_used).where(StreakFreeze.user_id == user.id)))
    if stored != set(state.freeze_dates) or user.streak_freeze_balance != state.freezes:
        db.execute(delete(StreakFreeze).where(StreakFreeze.user_id == user.id))
        db.add_all(StreakFreeze(user_id=user.id, local_date_used=d) for d in state.freeze_dates)
        user.streak_freeze_balance = state.freezes
        try:
            db.commit()
        except IntegrityError:
            db.rollback()  # a simultaneous request stored the same freezes
    return state
