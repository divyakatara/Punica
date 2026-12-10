from fastapi import APIRouter
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import UserProduct
from app.schemas.products import ShelfEntryOut
from app.services.products import shelf_entry_out

router = APIRouter(prefix="/shelf", tags=["shelf"])


@router.get("", response_model=list[ShelfEntryOut])
def list_shelf(user: CurrentUser, db: DbSession):
    entries = db.scalars(
        select(UserProduct).where(UserProduct.user_id == user.id).order_by(UserProduct.id)
    ).all()
    return [shelf_entry_out(entry, user) for entry in entries]
