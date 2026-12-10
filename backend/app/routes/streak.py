from fastapi import APIRouter
from pydantic import BaseModel

from app.deps import CurrentUser, DbSession, local_today
from app.services.streaks import refresh_streak

router = APIRouter(prefix="/streak", tags=["streak"])


class StreakOut(BaseModel):
    current: int
    longest: int
    freezes: int
    active_today: bool
    just_broken: bool
    previous: int


@router.get("", response_model=StreakOut)
def get_streak(user: CurrentUser, db: DbSession):
    state = refresh_streak(db, user, local_today(user))
    return StreakOut(**{name: getattr(state, name) for name in StreakOut.model_fields})
