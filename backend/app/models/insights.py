from datetime import date, datetime

from sqlalchemy import JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.common import timestamp_column, user_fk


class TriggerFinding(Base):
    __tablename__ = "trigger_findings"
    __table_args__ = (UniqueConstraint("user_id", "factor_type", "factor_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = user_fk()
    kind: Mapped[str] = mapped_column(String(8), default="trigger", nullable=False)  # or "helper"
    factor_type: Mapped[str] = mapped_column(String(20), nullable=False)
    factor_key: Mapped[str] = mapped_column(String(200), nullable=False)
    lag_days: Mapped[int] = mapped_column(nullable=False)  # 0 means "any of the last 3 days"
    effect_size: Mapped[float] = mapped_column(nullable=False)  # risk ratio
    confidence: Mapped[str] = mapped_column(String(6), nullable=False)
    score: Mapped[float] = mapped_column(nullable=False)  # ranking score
    evidence: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(9), default="suspect", nullable=False)
    is_current: Mapped[bool] = mapped_column(default=True, nullable=False)
    computed_at: Mapped[datetime] = timestamp_column()


class StreakFreeze(Base):
    __tablename__ = "streak_freezes"
    __table_args__ = (UniqueConstraint("user_id", "local_date_used"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = user_fk()
    local_date_used: Mapped[date] = mapped_column(nullable=False)
