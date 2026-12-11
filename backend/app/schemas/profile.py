from typing import Annotated, Literal
from zoneinfo import available_timezones

from pydantic import Field, StringConstraints, field_validator

from app.schemas.common import Strict, Tag

SkinType = Literal["oily", "dry", "combination", "normal", "sensitive", "acne_prone", "dehydrated", "not_sure"]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
City = Annotated[str, StringConstraints(strip_whitespace=True, max_length=120)]


class ProfileIn(Strict):
    """Partial update: only the fields that are sent change."""

    name: Name | None = None
    skin_types: list[SkinType] | None = Field(default=None, min_length=1, max_length=8)
    concerns: list[Tag] | None = Field(default=None, max_length=20)
    allergies: list[Tag] | None = Field(default=None, max_length=40)
    routine_time: Literal["5min", "10min", "20min", "30min"] | None = None
    timezone: str | None = None
    city: City | None = None
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    onboarded: bool | None = None
    reminders_enabled: bool | None = None

    @field_validator("skin_types", "allergies")
    @classmethod
    def exclusive_choices(cls, values: list[str] | None) -> list[str] | None:
        """ "Not sure" and "Nothing I know of" cannot be combined with other answers."""
        if values is None:
            return None
        values = list(dict.fromkeys(values))
        if len(values) > 1 and {"not_sure", "none"} & set(values):
            raise ValueError("That choice can't be combined with others")
        return values

    @field_validator("timezone")
    @classmethod
    def known_timezone(cls, value: str | None) -> str | None:
        if value is not None and value not in available_timezones():
            raise ValueError("Unknown timezone")
        return value
