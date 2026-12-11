from typing import Literal

from app.schemas.common import Out


class PlaceOut(Out):
    name: str
    region: str | None
    country: str | None
    lat: float
    lon: float


class WeatherOut(Out):
    status: Literal["ok", "no_location", "unavailable"]
    city: str | None = None
    uv_index: float | None = None
    temperature_c: float | None = None
    humidity: float | None = None
    us_aqi: float | None = None
    pm2_5: float | None = None
    tips: list[str] = []
