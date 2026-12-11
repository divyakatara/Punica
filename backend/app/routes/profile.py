from fastapi import APIRouter

from app.deps import CurrentUser, DbSession
from app.models.common import utcnow
from app.schemas.auth import UserOut
from app.schemas.profile import ProfileIn

router = APIRouter(prefix="/profile", tags=["profile"])
NOT_NULLABLE = {"name", "skin_types", "concerns", "allergies", "timezone", "reminders_enabled"}


@router.get("", response_model=UserOut)
def get_profile(user: CurrentUser):
    return UserOut.from_user(user)


@router.put("", response_model=UserOut)
def update_profile(body: ProfileIn, user: CurrentUser, db: DbSession):
    changes = body.model_dump(exclude_unset=True)
    onboarded = changes.pop("onboarded", None)
    for field, value in changes.items():
        if value is None and field in NOT_NULLABLE:
            continue
        setattr(user, field, value)
    if onboarded and user.onboarded_at is None:
        user.onboarded_at = utcnow()
    db.commit()
    return UserOut.from_user(user)
