import datetime as dt
from typing import Literal

from app.schemas.common import Out, Strict


class TimelineDay(Out):
    date: dt.date
    exposed: bool | None
    flare: bool | None


class FindingOut(Out):
    id: int
    kind: Literal["trigger", "helper"]
    factor_type: str
    factor_key: str
    label: str
    lag_days: int
    confidence: Literal["low", "medium", "high"]
    status: Literal["suspect", "confirmed", "dismissed"]
    is_current: bool
    risk_ratio: float
    risk_ratio_low: float
    risk_ratio_high: float
    sentence: str
    also: list[str]
    also_more: int
    similar: list[str]
    timeline: list[TimelineDay]


class InsightsOut(Out):
    ready: bool
    logged_days: int
    days_needed: int
    flare_days: int
    computed_at: dt.datetime | None
    triggers: list[FindingOut]
    helpers: list[FindingOut]


class FeedbackIn(Strict):
    verdict: Literal["confirmed", "dismissed", "suspect"]
