"""What a user does and notices, day by day.

Every daily value is nullable so that "not logged" is never confused with "no".
"""

from datetime import date, datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.catalog import Product
from app.models.common import timestamp_column, user_fk


class UserProduct(Base):
    __tablename__ = "user_products"
    __table_args__ = (UniqueConstraint("user_id", "product_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = user_fk()
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(10), default="active", nullable=False)
    opened_on: Mapped[date | None]
    expiry_months: Mapped[int | None]
    started_on: Mapped[date | None]
    stopped_on: Mapped[date | None]
    is_patch_test: Mapped[bool] = mapped_column(default=False, nullable=False)

    product: Mapped[Product] = relationship(lazy="joined")


class RoutineEvent(Base):
    __tablename__ = "routine_events"
    __table_args__ = (UniqueConstraint("user_id", "local_date", "slot", "product_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = user_fk()
    local_date: Mapped[date] = mapped_column(index=True, nullable=False)
    slot: Mapped[str] = mapped_column(String(2), nullable=False)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    logged_at: Mapped[datetime] = timestamp_column()


class DailyLog(Base):
    __tablename__ = "daily_logs"
    __table_args__ = (UniqueConstraint("user_id", "local_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = user_fk()
    local_date: Mapped[date] = mapped_column(nullable=False)

    skin_score: Mapped[int | None]
    breakout_count: Mapped[int | None]
    irritation: Mapped[int | None]
    dryness: Mapped[int | None]
    oiliness: Mapped[int | None]
    mood: Mapped[list[str] | None] = mapped_column(JSON(none_as_null=True))
    stress: Mapped[int | None]
    sleep_hours: Mapped[float | None]
    water_glasses: Mapped[int | None]
    exercise: Mapped[bool | None]
    alcohol: Mapped[bool | None]
    cycle_phase: Mapped[str | None] = mapped_column(String(12))
    digestion: Mapped[list[str] | None] = mapped_column(JSON(none_as_null=True))
    food: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    environment: Mapped[list[str] | None] = mapped_column(JSON(none_as_null=True))
    notes: Mapped[str | None] = mapped_column(Text)
    weather_snapshot: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    # Set only when the user saves a check-in (not when weather or the face map creates the row).
    checked_in_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = timestamp_column()

    breakouts: Mapped[list["Breakout"]] = relationship(
        back_populates="daily_log", cascade="all, delete-orphan", lazy="selectin"
    )


class Breakout(Base):
    __tablename__ = "breakouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    daily_log_id: Mapped[int] = mapped_column(
        ForeignKey("daily_logs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    zone: Mapped[str] = mapped_column(String(12), nullable=False)
    severity: Mapped[int] = mapped_column(nullable=False)
    type: Mapped[str] = mapped_column(String(12), nullable=False)

    daily_log: Mapped[DailyLog] = relationship(back_populates="breakouts")
