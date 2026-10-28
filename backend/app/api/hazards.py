"""
Hazard assessment, GIS spatial map layers, and community exposure endpoints.
"""
from fastapi import APIRouter, Query
from typing import Dict, Any
from app.schemas import MultiHazardAssessment, ExposureSummary
from app.services.risk_service import risk_service
from app.services.gis_service import gis_service

router = APIRouter(tags=["Hazard Assessment & GIS"])

@router.post("/hazards/assess", response_model=MultiHazardAssessment)
async def assess_hazards():
    return await risk_service.assess_current_risk()

@router.get("/hazards/map")
async def get_hazard_map_layers(
    operational_level: str = Query("NORMAL", description="Current operational threat level")
) -> Dict[str, Any]:
    flood_active = operational_level in ["WARNING", "CRITICAL"]
    landslide_active = operational_level in ["WARNING", "CRITICAL"]
    
    return {
        "locations": gis_service.get_locations(),
        "shelters": gis_service.get_shelters(),
        "roads": gis_service.get_roads(),
        "hazard_polygons": gis_service.get_hazard_polygons(flood_active, landslide_active)
    }

@router.get("/exposure", response_model=ExposureSummary)
async def get_exposure_summary(
    operational_level: str = Query("NORMAL", description="Current operational threat level")
):
    return gis_service.assess_exposure(operational_level)
