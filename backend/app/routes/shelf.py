from fastapi import APIRouter, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.deps import CurrentUser, DbSession, local_today
from app.errors import ApiError
from app.models import Product, UserProduct
from app.schemas.products import ShelfAddIn, ShelfEntryOut, ShelfUpdateIn
from app.services.community import visible_to
from app.services.products import shelf_entry_out

router = APIRouter(prefix="/shelf", tags=["shelf"])


def _own_entry(db, user_id: int, entry_id: int) -> UserProduct:
    entry = db.get(UserProduct, entry_id)
    if entry is None or entry.user_id != user_id:
        raise ApiError(404, "not_found", "That product isn't on your shelf.")
    return entry


@router.get("", response_model=list[ShelfEntryOut])
def list_shelf(user: CurrentUser, db: DbSession):
    entries = db.scalars(
        select(UserProduct).where(UserProduct.user_id == user.id).order_by(UserProduct.id)
    ).all()
    return [shelf_entry_out(entry, user) for entry in entries]


@router.post("", response_model=ShelfEntryOut, status_code=201)
def add_to_shelf(body: ShelfAddIn, user: CurrentUser, db: DbSession):
    product = db.scalar(select(Product).where(Product.id == body.product_id, visible_to(user.id)))
    if product is None:
        raise ApiError(404, "not_found", "We couldn't find that product.")
    entry = UserProduct(
        user_id=user.id, product=product, opened_on=body.opened_on, expiry_months=body.expiry_months,
        is_patch_test=body.patch_test, started_on=local_today(user),
    )
    db.add(entry)
    product.times_added = Product.times_added + 1
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "already_on_shelf", "That product is already on your shelf.") from None
    return shelf_entry_out(entry, user)


@router.patch("/{entry_id}", response_model=ShelfEntryOut)
def update_entry(entry_id: int, body: ShelfUpdateIn, user: CurrentUser, db: DbSession):
    entry = _own_entry(db, user.id, entry_id)
    changes = body.model_dump(exclude_unset=True)
    if status := changes.get("status"):
        entry.stopped_on = None if status == "active" else local_today(user)
    if changes.get("is_patch_test") and not entry.is_patch_test:
        entry.started_on = local_today(user)  # day one of the patch test
    for field, value in changes.items():
        if value is None and field in {"status", "is_patch_test"}:
            continue
        setattr(entry, field, value)
    db.commit()
    return shelf_entry_out(entry, user)


@router.delete("/{entry_id}", status_code=204)
def remove_entry(entry_id: int, user: CurrentUser, db: DbSession):
    """Take a product off the shelf. Past routine logs keep their history."""
    db.delete(_own_entry(db, user.id, entry_id))
    db.commit()
    return Response(status_code=204)
