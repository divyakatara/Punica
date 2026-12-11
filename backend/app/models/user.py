from datetime import datetime

from sqlalchemy import JSON, DateTime, String, false
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.common import timestamp_column


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(80), default="", nullable=False)

    skin_types: Mapped[list[str]] = mapped_column(JSON, default=list, server_default="[]", nullable=False)
    concerns: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    allergies: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    routine_time: Mapped[str | None] = mapped_column(String(10))
    onboarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    city: Mapped[str | None] = mapped_column(String(120))
    lat: Mapped[float | None]
    lon: Mapped[float | None]

    reminders_enabled: Mapped[bool] = mapped_column(default=False, server_default=false(), nullable=False)
    streak_freeze_balance: Mapped[int] = mapped_column(default=0, nullable=False)
    created_at: Mapped[datetime] = timestamp_column()
