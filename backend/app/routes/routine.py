from datetime import date

from fastapi import APIRouter
from sqlalchemy import delete, select

from app.deps import CurrentUser, DbSession, check_log_date
from app.errors import ApiError
from app.models import RoutineEvent, UserProduct
from app.schemas.routine import ConflictOut, RoutineIn, RoutineOut
from app.services.conflicts import check_day, check_shelf
from app.services.shelf import shelf_items

router = APIRouter(prefix="/routine", tags=["routine"])


def _routine(db, user_id: int, day: date) -> RoutineOut:
    events = db.scalars(
        select(RoutineEvent)
        .where(RoutineEvent.user_id == user_id, RoutineEvent.local_date == day)
        .order_by(RoutineEvent.id)
    ).all()
    am = [e.product_id for e in events if e.slot == "am"]
    pm = [e.product_id for e in events if e.slot == "pm"]
    items = shelf_items(db, user_id)
    conflicts = check_day([items[i] for i in am if i in items], [items[i] for i in pm if i in items])
    return RoutineOut(local_date=day, am=am, pm=pm, conflicts=[c.to_dict() for c in conflicts])


@router.get("/conflicts/shelf", response_model=list[ConflictOut])
def shelf_conflicts(user: CurrentUser, db: DbSession):
    """Clashes across everything currently active, whatever the day."""
    items = shelf_items(db, user.id, active_only=True)
    return [c.to_dict() for c in check_shelf(items.values())]


@router.get("/{day}", response_model=RoutineOut)
def get_routine(day: date, user: CurrentUser, db: DbSession):
    return _routine(db, user.id, day)


@router.put("/{day}", response_model=RoutineOut)
def set_routine(day: date, body: RoutineIn, user: CurrentUser, db: DbSession):
    check_log_date(day, user)
    on_shelf = set(db.scalars(select(UserProduct.product_id).where(UserProduct.user_id == user.id)))
    already_logged = set(db.scalars(
        select(RoutineEvent.product_id).where(RoutineEvent.user_id == user.id, RoutineEvent.local_date == day)
    ))
    if not set(body.am + body.pm) <= on_shelf | already_logged:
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
