from typing import Annotated, Literal
from zoneinfo import available_timezones

from pydantic import Field, StringConstraints, field_validator

from app.schemas.common import Strict, Tag

SkinType = Literal["oily", "dry", "combination", "normal", "sensitive"]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
City = Annotated[str, StringConstraints(strip_whitespace=True, max_length=120)]


class ProfileIn(Strict):
    """Partial update: only the fields that are sent change."""

    name: Name | None = None
    skin_type: SkinType | None = None
    concerns: list[Tag] | None = Field(default=None, max_length=20)
    allergies: list[Tag] | None = Field(default=None, max_length=40)
    routine_time: Literal["5min", "10min", "20min", "30min"] | None = None
    timezone: str | None = None
    city: City | None = None
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    onboarded: bool | None = None

    @field_validator("timezone")
    @classmethod
    def known_timezone(cls, value: str | None) -> str | None:
        if value is not None and value not in available_timezones():
            raise ValueError("Unknown timezone")
        return value
