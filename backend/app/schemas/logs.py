import datetime as dt
from typing import Literal

from pydantic import Field

from app.schemas.common import Out, Strict, Tag

Zone = Literal["forehead", "nose", "left_cheek", "right_cheek", "chin", "jaw", "neck", "other"]
BreakoutType = Literal["whitehead", "papule", "cystic", "irritation", "other"]
CyclePhase = Literal["menstrual", "follicular", "ovulation", "luteal", "unknown"]


class Food(Strict):
    breakfast: str = Field(default="", max_length=300)
    lunch: str = Field(default="", max_length=300)
    dinner: str = Field(default="", max_length=300)
    snacks: str = Field(default="", max_length=300)
    tags: list[Tag] = Field(default_factory=list, max_length=20)


class DailyValues(Strict):
    skin_score: int | None = Field(default=None, ge=1, le=5)
    breakout_count: int | None = Field(default=None, ge=0, le=100)
    irritation: int | None = Field(default=None, ge=0, le=3)
    dryness: int | None = Field(default=None, ge=0, le=3)
    oiliness: int | None = Field(default=None, ge=0, le=3)
    mood: list[Tag] | None = Field(default=None, max_length=20)
    stress: int | None = Field(default=None, ge=1, le=5)
    sleep_hours: float | None = Field(default=None, ge=0, le=24)
    water_glasses: int | None = Field(default=None, ge=0, le=40)
    exercise: bool | None = None
    alcohol: bool | None = None
    cycle_phase: CyclePhase | None = None
    digestion: list[Tag] | None = Field(default=None, max_length=20)
    food: Food | None = None
    environment: list[Tag] | None = Field(default=None, max_length=20)
    notes: str | None = Field(default=None, max_length=2000)


class DailyLogIn(DailyValues):
    """The whole check-in for one date. Omitted values are stored as "not logged"."""

    local_date: dt.date


class BreakoutIn(Strict):
    zone: Zone
    severity: int = Field(ge=1, le=3)
    type: BreakoutType = "other"


class BreakoutsIn(Strict):
    breakouts: list[BreakoutIn] = Field(max_length=40)


class BreakoutOut(Out):
    zone: str
    severity: int
    type: str


class DailyLogOut(Out):
    local_date: dt.date
    skin_score: int | None
    breakout_count: int | None
    irritation: int | None
    dryness: int | None
    oiliness: int | None
    mood: list[str] | None
    stress: int | None
    sleep_hours: float | None
    water_glasses: int | None
    exercise: bool | None
    alcohol: bool | None
    cycle_phase: str | None
    digestion: list[str] | None
    food: dict | None
    environment: list[str] | None
    notes: str | None
    weather_snapshot: dict | None
    checked_in_at: dt.datetime | None
    breakouts: list[BreakoutOut]
