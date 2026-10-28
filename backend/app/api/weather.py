"""
Weather API endpoints for current conditions and forecast.
"""
from fastapi import APIRouter, Query
from app.config import settings
from app.schemas import WeatherResponse
from app.services.weather_service import weather_service

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/current", response_model=WeatherResponse)
async def get_current_weather(
    lat: float = Query(settings.DEFAULT_LAT, description="Target latitude"),
    lon: float = Query(settings.DEFAULT_LON, description="Target longitude")
):
    return await weather_service.get_weather(lat=lat, lon=lon)

@router.get("/forecast", response_model=WeatherResponse)
async def get_weather_forecast(
    lat: float = Query(settings.DEFAULT_LAT, description="Target latitude"),
    lon: float = Query(settings.DEFAULT_LON, description="Target longitude")
):
    return await weather_service.get_weather(lat=lat, lon=lon)
