"""Shared FastAPI dependencies."""

from datetime import date, timedelta
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import ApiError
from app.models import User
from app.models.common import utcnow
from app.security import read_access_token

_bearer = HTTPBearer(auto_error=False)
DbSession = Annotated[Session, Depends(get_db)]
EARLIEST_LOG_DATE = date(2020, 1, 1)


def get_current_user(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    user_id = read_access_token(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise ApiError(401, "unauthorized", "Please log in again.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def local_today(user: User) -> date:
    """Today's date where the user is."""
    return utcnow().astimezone(ZoneInfo(user.timezone)).date()


def check_log_date(day: date, user: User) -> date:
    # One day of slack covers a device whose timezone differs from the saved one.
    if not EARLIEST_LOG_DATE <= day <= local_today(user) + timedelta(days=1):
        raise ApiError(422, "invalid_date", "That date can't be logged.")
    return day
