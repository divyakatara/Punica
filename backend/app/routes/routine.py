from datetime import date

from fastapi import APIRouter
from sqlalchemy import delete, select

from app.deps import CurrentUser, DbSession, check_log_date
from app.errors import ApiError
from app.models import RoutineEvent, UserProduct
from app.schemas.routine import RoutineIn, RoutineOut

router = APIRouter(prefix="/routine", tags=["routine"])


def _routine(db, user_id: int, day: date) -> RoutineOut:
    events = db.scalars(
        select(RoutineEvent)
        .where(RoutineEvent.user_id == user_id, RoutineEvent.local_date == day)
        .order_by(RoutineEvent.id)
    ).all()
    return RoutineOut(
        local_date=day,
        am=[e.product_id for e in events if e.slot == "am"],
        pm=[e.product_id for e in events if e.slot == "pm"],
    )


@router.get("/{day}", response_model=RoutineOut)
def get_routine(day: date, user: CurrentUser, db: DbSession):
    return _routine(db, user.id, day)


@router.put("/{day}", response_model=RoutineOut)
def set_routine(day: date, body: RoutineIn, user: CurrentUser, db: DbSession):
    check_log_date(day, user)
    on_shelf = set(db.scalars(select(UserProduct.product_id).where(UserProduct.user_id == user.id)))
    if not set(body.am + body.pm) <= on_shelf:
        raise ApiError(404, "product_not_on_shelf", "Add the product to your shelf first.")

    db.execute(
        delete(RoutineEvent).where(RoutineEvent.user_id == user.id, RoutineEvent.local_date == day)
    )
    for slot, ids in (("am", body.am), ("pm", body.pm)):
        db.add_all(
            RoutineEvent(user_id=user.id, local_date=day, slot=slot, product_id=pid)
            for pid in dict.fromkeys(ids)  # drop repeats, keep order
        )
    db.commit()
    return _routine(db, user.id, day)
