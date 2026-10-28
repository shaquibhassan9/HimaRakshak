"""
Health check and system status endpoint.
"""
from datetime import datetime, timezone
from fastapi import APIRouter
from app.config import settings
from app.schemas import HealthResponse
from app.models.flood_model import flood_model_instance
from app.models.landslide_model import landslide_model_instance
from app.services.alert_service import alert_service
from app.services.weather_service import weather_service

router = APIRouter(tags=["Health & Status"])

@router.get("/health", response_model=HealthResponse)
async def get_health():
    models_status = {
        "flood_model": flood_model_instance.model is not None,
        "landslide_model": landslide_model_instance.model is not None,
        "shap_explainer": flood_model_instance.explainer is not None
    }
    
    active_alerts = len([a for a in alert_service.get_all_alerts() if a.alert_status == "ACTIVE"])
    
    return HealthResponse(
        status="HEALTHY",
        app_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        mode=weather_service.simulation_mode if weather_service.simulation_mode != "normal" else ("live" if settings.GOOGLE_WEATHER_API_KEY and settings.APP_MODE == "live" else "demo"),
        study_region=settings.DEFAULT_REGION_NAME,
        models_loaded=models_status,
        timestamp=datetime.now(timezone.utc),
        active_warnings_count=active_alerts
    )
