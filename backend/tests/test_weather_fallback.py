"""
Tests for automatic live failover from Open-Meteo HTTP 429 to MET Norway Locationforecast 2.0.
"""

from fastapi.testclient import TestClient

from app.api import hazards as hazards_api
from app.config import settings
from app.main import app
from app.services.weather_service import (
    MET_NORWAY_FORECAST_URL,
    OPEN_METEO_FLOOD_URL,
    OPEN_METEO_FORECAST_URL,
    weather_service,
)

client = TestClient(app)


def _sample_met_norway_payload():
    return {
        "properties": {
            "timeseries": [
                {
                    "time": f"2026-12-25T{17 + i:02d}:00:00Z",
                    "data": {
                        "instant": {
                            "details": {
                                "air_temperature": 9.5,
                                "relative_humidity": 53.4,
                                "wind_speed": 2.3,
                                "air_pressure_at_sea_level": 1022.0,
                            }
                        },
                        "next_1_hours": {
                            "summary": {"symbol_code": "partlycloudy_night"},
                            "details": {"precipitation_amount": 0.0},
                        },
                        "next_6_hours": {
                            "summary": {"symbol_code": "partlycloudy_night"},
                            "details": {"precipitation_amount": 0.0},
                        },
                    },
                }
                for i in range(7)
            ]
        }
    }


def test_open_meteo_429_falls_back_to_met_norway_live(monkeypatch):
    saved_coord_cache = dict(weather_service._coord_cache)
    saved_discharge_cache = dict(weather_service._discharge_cache)
    saved_districts_cache = hazards_api._districts_live_cache

    try:
        monkeypatch.setattr(settings, "APP_MODE", "live")
        weather_service._coord_cache.clear()
        weather_service._discharge_cache.clear()
        hazards_api._districts_live_cache = None

        met_payload = _sample_met_norway_payload()
        calls = []

        async def fake_request(http_client, url, params, api_label):
            calls.append(url)
            if url in (OPEN_METEO_FORECAST_URL, OPEN_METEO_FLOOD_URL):
                return None, f"{api_label} HTTP 429"
            if url == MET_NORWAY_FORECAST_URL:
                return met_payload, None
            return None, "Unexpected URL"

        monkeypatch.setattr(weather_service, "_request_with_retry", fake_request)

        resp = client.get("/api/hazards/districts-live")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_districts"] == 13
        assert data["data_mode"] == "live"
        assert "MET Norway" in data.get("data_source_note", "")
        assert all(d["data_mode"] == "live" for d in data["districts"])
        assert any(url == MET_NORWAY_FORECAST_URL for url in calls)

        # Single-coord /api/weather/current reuses cached live MET Norway entry immediately
        w_resp = client.get("/api/weather/current")
        assert w_resp.status_code == 200
        w_data = w_resp.json()
        assert w_data["data_mode"] == "live"
        assert w_data["current"]["temperature_c"] == 9.5
        assert w_data["current"]["wind_speed_kmh"] == 8.3  # 2.3 m/s * 3.6

        # Calm live weather across 13 districts produces 0 spurious alerts
        al_resp = client.get("/api/alerts")
        assert al_resp.status_code == 200
        assert al_resp.json() == []
    finally:
        weather_service._coord_cache = saved_coord_cache
        weather_service._discharge_cache = saved_discharge_cache
        hazards_api._districts_live_cache = saved_districts_cache
