from datetime import date, timedelta

from fastapi import APIRouter
from sqlalchemy import select

from app.deps import CurrentUser, DbSession, check_log_date, local_today
from app.errors import ApiError
from app.models import Breakout, DailyLog
from app.models.common import utcnow
from app.schemas.logs import BreakoutsIn, DailyLogIn, DailyLogOut
from app.services.logs import find_log, get_or_create_log

router = APIRouter(prefix="/logs", tags=["logs"])
MAX_RANGE_DAYS = 400


@router.put("", response_model=DailyLogOut)
def upsert_log(body: DailyLogIn, user: CurrentUser, db: DbSession):
    log = get_or_create_log(db, user.id, check_log_date(body.local_date, user))
    for field, value in body.model_dump(exclude={"local_date"}).items():
        # An omitted count must not erase what the face map recorded.
        if field == "breakout_count" and value is None and log.breakouts:
            continue
        setattr(log, field, value)
    log.checked_in_at = log.updated_at = utcnow()
    db.commit()
    return log


@router.get("", response_model=list[DailyLogOut])
def list_logs(user: CurrentUser, db: DbSession, start: date | None = None, end: date | None = None):
    end = end or local_today(user) + timedelta(days=1)
    start = start or end - timedelta(days=30)
    if start > end or (end - start).days > MAX_RANGE_DAYS:
        raise ApiError(422, "invalid_range", f"Pick a range of at most {MAX_RANGE_DAYS} days.")
    query = (
        select(DailyLog)
        .where(DailyLog.user_id == user.id, DailyLog.local_date.between(start, end))
        .order_by(DailyLog.local_date)
    )
    return db.scalars(query).all()


@router.get("/{day}/breakouts", response_model=DailyLogOut)
def get_breakouts(day: date, user: CurrentUser, db: DbSession):
    log = find_log(db, user.id, day)
    if log is None:
        raise ApiError(404, "not_found", "Nothing logged for that day.")
    return log


@router.put("/{day}/breakouts", response_model=DailyLogOut)
def set_breakouts(day: date, body: BreakoutsIn, user: CurrentUser, db: DbSession):
    """Replace the day's face map. An empty list records a clear-skin day."""
    log = get_or_create_log(db, user.id, check_log_date(day, user))
    log.breakouts = [Breakout(**item.model_dump()) for item in body.breakouts]
    log.breakout_count = len(body.breakouts)
    log.updated_at = utcnow()
    db.commit()
    return log
