"""Weather and air quality from Open-Meteo (free, no key), cached per user per day."""

import logging
from datetime import date

import httpx
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User, WeatherCache
from app.services.logs import get_or_create_log
from app.services.triggers.features import HIGH_HUMIDITY, HIGH_UV, POOR_AQI

logger = logging.getLogger("punica")

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
TIMEOUT_SECONDS = 6.0
LOW_HUMIDITY = 35
MAX_TIPS = 3


class WeatherUnavailable(Exception):
    pass


def _get(url: str, params: dict) -> dict:
    try:
        response = httpx.get(url, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as error:
        logger.warning("Open-Meteo request failed: %s", type(error).__name__)
        raise WeatherUnavailable from error


def search_places(query: str) -> list[dict]:
    results = _get(GEOCODE_URL, {"name": query, "count": 6, "language": "en"}).get("results") or []
    return [{"name": r["name"], "region": r.get("admin1"), "country": r.get("country"),
             "lat": r["latitude"], "lon": r["longitude"]} for r in results]


def fetch_day(lat: float, lon: float) -> dict:
    """Today's readings. Air quality is optional: its failure does not hide the weather."""
    where = {"latitude": lat, "longitude": lon, "timezone": "auto"}
    daily = _get(FORECAST_URL, {
        **where, "forecast_days": 1,
        "daily": "uv_index_max,temperature_2m_max,relative_humidity_2m_mean",
    }).get("daily") or {}

    def first(key: str):
        values = daily.get(key) or [None]
        return values[0]

    try:
        air = _get(AIR_URL, {**where, "current": "us_aqi,pm2_5"}).get("current") or {}
    except WeatherUnavailable:
        air = {}
    return {
        "uv_index": first("uv_index_max"),
        "temperature_c": first("temperature_2m_max"),
        "humidity": first("relative_humidity_2m_mean"),
        "us_aqi": air.get("us_aqi"),
        "pm2_5": air.get("pm2_5"),
    }


def tips_for(readings: dict) -> list[str]:
    uv, humidity, aqi = readings.get("uv_index"), readings.get("humidity"), readings.get("us_aqi")
    tips = []
    if uv is not None and uv >= HIGH_UV:
        tips.append("UV is high today. Reapply SPF every couple of hours if you're outside.")
    if aqi is not None and aqi > POOR_AQI:
        tips.append("The air is heavy today. A double cleanse tonight will help lift it off.")
    if humidity is not None and humidity < LOW_HUMIDITY:
        tips.append("The air is dry. Reach for a richer moisturiser.")
    if humidity is not None and humidity >= HIGH_HUMIDITY:
        tips.append("It's humid. Lighter layers may feel more comfortable.")
    return tips[:MAX_TIPS] or ["Gentle skies today. Your usual routine, plus SPF, is plenty."]


def today_for(db: Session, user: User, today: date) -> dict:
    """Cached readings for the user's saved location, also stored on today's log."""
    cached = db.scalar(select(WeatherCache).where(
        WeatherCache.user_id == user.id, WeatherCache.local_date == today))
    here = [round(user.lat, 3), round(user.lon, 3)]
    if cached is not None and cached.payload.get("location") == here:
        return cached.payload["readings"]

    readings = fetch_day(user.lat, user.lon)
    try:
        get_or_create_log(db, user.id, today).weather_snapshot = readings
        if cached is None:
            cached = WeatherCache(user_id=user.id, local_date=today)
            db.add(cached)
        # A missing air reading is not marked as cached, so a later visit tries again.
        cached.payload = {"location": here if readings["us_aqi"] is not None else None, "readings": readings}
        db.commit()
    except IntegrityError:
        db.rollback()  # a simultaneous request saved the same day first
    return readings
