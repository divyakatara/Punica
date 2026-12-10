from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DailyLog


def find_log(db: Session, user_id: int, day: date) -> DailyLog | None:
    return db.scalar(select(DailyLog).where(DailyLog.user_id == user_id, DailyLog.local_date == day))


def get_or_create_log(db: Session, user_id: int, day: date) -> DailyLog:
    log = find_log(db, user_id, day)
    if log is None:
        log = DailyLog(user_id=user_id, local_date=day, breakouts=[])
        db.add(log)
    return log
