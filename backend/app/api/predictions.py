"""
Machine Learning hazard prediction endpoints for flash floods and landslides.
"""
from fastapi import APIRouter
from app.schemas import (
    FloodPredictionRequest,
    FloodPredictionResponse,
    LandslidePredictionRequest,
    LandslidePredictionResponse
)
from app.services.flood_service import flood_service
from app.services.landslide_service import landslide_service

router = APIRouter(prefix="/predict", tags=["Hazard Predictions"])

@router.post("/flood", response_model=FloodPredictionResponse)
def predict_flood(req: FloodPredictionRequest):
    return flood_service.predict_flood(req)

@router.post("/landslide", response_model=LandslidePredictionResponse)
def predict_landslide(req: LandslidePredictionRequest):
    return landslide_service.predict_landslide(req)

@router.get("/models-info")
def get_models_info():
    import json
    from app.config import settings
    if settings.MODEL_METADATA_PATH.exists():
        with open(settings.MODEL_METADATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}
