import datetime as dt

from pydantic import Field

from app.schemas.common import Out, Strict


class RoutineIn(Strict):
    """Product ids used in each slot on one day. Replaces what was there."""

    am: list[int] = Field(default_factory=list, max_length=30)
    pm: list[int] = Field(default_factory=list, max_length=30)


class ConflictOut(Out):
    rule_id: str
    severity: str
    title: str
    explanation: str
    suggestion: str
    slot: str
    product_ids: list[int]
    product_names: list[str]


class RoutineOut(Out):
    local_date: dt.date
    am: list[int]
    pm: list[int]
    conflicts: list[ConflictOut] = []
