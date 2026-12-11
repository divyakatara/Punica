import httpx
import pytest

from app.deps import local_today
from app.models import DailyLog, User, WeatherCache
from app.services import weather

FORECAST = {"daily": {"uv_index_max": [8.2], "temperature_2m_max": [31.0], "relative_humidity_2m_mean": [30]}}
AIR = {"current": {"us_aqi": 140, "pm2_5": 52.5}}
PLACES = {"results": [{"name": "Pune", "admin1": "Maharashtra", "country": "India", "latitude": 18.52,
                       "longitude": 73.86}]}


@pytest.fixture
def open_meteo(monkeypatch):
    """Fake Open-Meteo. `calls` records URLs; set `fail` to a URL to break it."""
    state = {"calls": [], "fail": set()}

    def fake_get(url, params=None, timeout=None, **_):
        state["calls"].append(url)
        request = httpx.Request("GET", url)
        if url in state["fail"]:
            raise httpx.ConnectTimeout("slow", request=request)
        payload = {weather.FORECAST_URL: FORECAST, weather.AIR_URL: AIR, weather.GEOCODE_URL: PLACES}[url]
        return httpx.Response(200, json=payload, request=request)

    monkeypatch.setattr(weather.httpx, "get", fake_get)
    return state


def set_city(client, headers, lat=18.52, lon=73.86):
    assert client.put("/profile", json={"city": "Pune", "lat": lat, "lon": lon}, headers=headers).status_code == 200


def test_without_a_city_nothing_is_fetched(client, alice, open_meteo):
    assert client.get("/weather/today", headers=alice[0]).json()["status"] == "no_location"
    assert open_meteo["calls"] == []


def test_readings_tips_and_snapshot(client, alice, db, open_meteo):
    headers, user_id = alice
    set_city(client, headers)
    body = client.get("/weather/today", headers=headers).json()
    assert (body["status"], body["city"], body["uv_index"], body["us_aqi"]) == ("ok", "Pune", 8.2, 140)
    assert len(body["tips"]) == 3
    assert any("SPF" in t for t in body["tips"]) and any("double cleanse" in t for t in body["tips"])
    log = db.query(DailyLog).filter_by(user_id=user_id).one()
    assert log.weather_snapshot["humidity"] == 30 and log.checked_in_at is None


def test_cached_for_the_day_and_refetched_after_moving(client, alice, open_meteo):
    headers, _ = alice
    set_city(client, headers)
    client.get("/weather/today", headers=headers)
    client.get("/weather/today", headers=headers)
    assert len(open_meteo["calls"]) == 2  # forecast + air, once
    set_city(client, headers, lat=51.5, lon=-0.12)
    client.get("/weather/today", headers=headers)
    assert len(open_meteo["calls"]) == 4


def test_checking_in_keeps_the_weather(client, alice, db, open_meteo):
    headers, user_id = alice
    set_city(client, headers)
    client.get("/weather/today", headers=headers)
    day = db.query(DailyLog).filter_by(user_id=user_id).one().local_date
    saved = client.put("/logs", json={"local_date": day.isoformat(), "skin_score": 4}, headers=headers).json()
    assert saved["weather_snapshot"]["uv_index"] == 8.2


def test_forecast_down_is_reported_not_raised(client, alice, open_meteo):
    headers, _ = alice
    set_city(client, headers)
    open_meteo["fail"].add(weather.FORECAST_URL)
    assert client.get("/weather/today", headers=headers).json()["status"] == "unavailable"


def test_air_quality_down_keeps_weather_and_retries(client, alice, open_meteo):
    headers, _ = alice
    set_city(client, headers)
    open_meteo["fail"].add(weather.AIR_URL)
    body = client.get("/weather/today", headers=headers).json()
    assert body["status"] == "ok" and body["us_aqi"] is None
    open_meteo["fail"].clear()
    assert client.get("/weather/today", headers=headers).json()["us_aqi"] == 140


def test_city_search(client, alice, open_meteo):
    headers, _ = alice
    assert client.get("/weather/places?q=pune", headers=headers).json()[0]["region"] == "Maharashtra"
    open_meteo["fail"].add(weather.GEOCODE_URL)
    assert client.get("/weather/places?q=pune", headers=headers).status_code == 502
    assert client.get("/weather/places?q=p", headers=headers).status_code == 422


def test_mild_day_gets_one_calm_tip():
    assert len(weather.tips_for({"uv_index": 2, "humidity": 55, "us_aqi": 40})) == 1
    assert len(weather.tips_for({})) == 1


def test_two_requests_at_once_do_not_clash(client, alice, session_factory, open_meteo, monkeypatch):
    """Another request saves today's row while this one is still waiting on the weather API."""
    headers, user_id = alice
    set_city(client, headers)
    real_fetch = weather.fetch_day

    def fetch_while_someone_else_saves(lat, lon):
        readings = real_fetch(lat, lon)
        with session_factory() as other:
            user = other.get(User, user_id)
            other.add(WeatherCache(user_id=user_id, local_date=local_today(user),
                                   payload={"location": None, "readings": readings}))
            other.commit()
        return readings

    monkeypatch.setattr(weather, "fetch_day", fetch_while_someone_else_saves)
    response = client.get("/weather/today", headers=headers)
    assert response.status_code == 200 and response.json()["uv_index"] == 8.2
