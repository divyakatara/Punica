from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import UserProduct
from app.services.conflicts import ShelfItem


def shelf_items(db: Session, user_id: int, active_only: bool = False) -> dict[int, ShelfItem]:
    """The user's products, keyed by product id, ready for conflict checks."""
    query = select(UserProduct).where(UserProduct.user_id == user_id)
    if active_only:
        query = query.where(UserProduct.status == "active")
    return {up.product_id: ShelfItem.from_product(up.product) for up in db.scalars(query)}
