from datetime import date, datetime

from sqlalchemy import JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.common import timestamp_column, user_fk


class ProductSearchCache(Base):
    __tablename__ = "product_search_cache"

    query: Mapped[str] = mapped_column(String(120), primary_key=True)
    product_ids: Mapped[list[int]] = mapped_column(JSON, nullable=False)
    fetched_at: Mapped[datetime] = timestamp_column()


class WeatherCache(Base):
    __tablename__ = "weather_cache"
    __table_args__ = (UniqueConstraint("user_id", "local_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = user_fk()
    local_date: Mapped[date] = mapped_column(nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
