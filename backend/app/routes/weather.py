from typing import Annotated

from fastapi import APIRouter, Query

from app.deps import CurrentUser, DbSession, local_today
from app.errors import ApiError
from app.schemas.weather import PlaceOut, WeatherOut
from app.services import weather

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/today", response_model=WeatherOut)
def today(user: CurrentUser, db: DbSession):
    if user.lat is None or user.lon is None:
        return WeatherOut(status="no_location")
    try:
        readings = weather.today_for(db, user, local_today(user))
    except weather.WeatherUnavailable:
        return WeatherOut(status="unavailable", city=user.city)
    return WeatherOut(status="ok", city=user.city, tips=weather.tips_for(readings), **readings)


@router.get("/places", response_model=list[PlaceOut])
def places(user: CurrentUser, q: Annotated[str, Query(min_length=2, max_length=80)]):
    try:
        return weather.search_places(q)
    except weather.WeatherUnavailable as error:
        raise ApiError(502, "places_unavailable", "City search isn't responding. Try again shortly.") from error
