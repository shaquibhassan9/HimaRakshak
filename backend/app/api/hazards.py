"""
Hazard assessment, statewide 13-district live monitoring, GIS spatial map layers,
and community exposure endpoints.
"""

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, Query

from app.config import settings
from app.schemas import (
    ExposureSummary,
    FloodPredictionRequest,
    LandslidePredictionRequest,
    MultiHazardAssessment,
)
from app.services.flood_service import flood_service
from app.services.gis_service import gis_service
from app.services.landslide_service import landslide_service
from app.services.risk_service import risk_service
from app.services.weather_service import weather_service

router = APIRouter(tags=["Hazard Assessment & GIS"])

# 15-minute fresh cache + 2-hour stale-while-error cache for live 13-district payload
DISTRICTS_CACHE_TTL_SECONDS = 900
DISTRICTS_STALE_TTL_SECONDS = 7200
_districts_live_cache: Optional[Tuple[datetime, Dict[str, Any]]] = None


def _combine_operational_level(flood_cat: str, landslide_cat: str) -> str:
    """Combine Flood and Landslide risk categories into one operational level."""
    if flood_cat == "Critical" or landslide_cat == "Critical" or (flood_cat == "High" and landslide_cat == "High"):
        return "CRITICAL"
    if flood_cat == "High" or landslide_cat == "High":
        return "WARNING"
    if flood_cat == "Moderate" or landslide_cat == "Moderate":
        return "WATCH"
    return "NORMAL"


@router.post("/hazards/assess", response_model=MultiHazardAssessment)
async def assess_hazards():
    return await risk_service.assess_current_risk()


@router.get("/hazards/districts-live")
async def get_districts_live() -> Dict[str, Any]:
    """
    Fetch real-time Open-Meteo weather & river discharge for all 13 Uttarakhand
    districts using 2 batched HTTP requests (with 10-min fresh + 2-hr
    stale-while-error cache) and run real Flood & Landslide ML predictions.
    """
    global _districts_live_cache
    now_utc = datetime.now(timezone.utc)

    # Return cached live payload when in normal mode and cache is fresh (< 10 minutes)
    if (
        weather_service.simulation_mode == "normal"
        and _districts_live_cache is not None
        and (now_utc - _districts_live_cache[0]).total_seconds() < DISTRICTS_CACHE_TTL_SECONDS
    ):
        cached_payload = dict(_districts_live_cache[1])
        cached_payload["cached"] = True
        return cached_payload

    districts_path = settings.DATA_PATH / "uttarakhand_districts.json"
    with open(districts_path, "r", encoding="utf-8") as f:
        districts_meta: Dict[str, Dict[str, Any]] = json.load(f).get("districts", {})

    district_items = list(districts_meta.items())
    coords = [(float(info["latitude"]), float(info["longitude"])) for _, info in district_items]

    weather_results, batch_meta = await weather_service.get_weather_batch(coords)

    district_summaries: List[Dict[str, Any]] = []
    modes_seen = set()

    for (name, info), weather_resp in zip(district_items, weather_results):
        acc = weather_resp.rainfall_accumulations
        obs = weather_resp.current
        modes_seen.add(weather_resp.data_mode)

        r1h = float(acc.get("rainfall_1h_mm", 0.0))
        r3h = float(acc.get("rainfall_3h_mm", 0.0))
        r6h = float(acc.get("rainfall_6h_mm", 0.0))
        r24h = float(acc.get("rainfall_24h_mm", 0.0))
        r7d = float(acc.get("antecedent_rainfall_7d_mm", min(350.0, r24h * 1.8)))
        next3h = float(acc.get("forecast_precip_next3h_mm", 0.0))
        soil_m = float(acc.get("soil_moisture_fraction", 0.35))
        river_q = float(acc.get("river_discharge_m3s", 15.0))
        river_lvl = float(acc.get("river_level_m", 1.5))
        river_chg = float(acc.get("river_level_change_1h_m", 0.0))

        flood_req = FloodPredictionRequest(
            rainfall_1h_mm=r1h,
            rainfall_3h_mm=r3h,
            rainfall_6h_mm=r6h,
            rainfall_24h_mm=r24h,
            forecast_precip_next3h_mm=next3h,
            soil_moisture_fraction=soil_m,
            river_level_m=river_lvl,
            river_level_change_1h_m=river_chg,
            elevation_m=float(info["elevation_m"]),
            slope_degrees=float(info["slope_degrees"]),
            distance_to_river_m=float(info["distance_to_river_m"]),
        )
        landslide_req = LandslidePredictionRequest(
            rainfall_1h_mm=r1h,
            rainfall_3h_mm=r3h,
            rainfall_6h_mm=r6h,
            rainfall_24h_mm=r24h,
            antecedent_rainfall_7d_mm=r7d,
            soil_moisture_fraction=soil_m,
            slope_angle_degrees=float(info["slope_degrees"]),
            elevation_m=float(info["elevation_m"]),
            terrain_curvature=float(info["terrain_curvature"]),
            historical_landslide_density=float(info["historical_landslide_density"]),
        )

        flood_pred = flood_service.predict_flood(flood_req)
        landslide_pred = landslide_service.predict_landslide(landslide_req)
        op_level = _combine_operational_level(flood_pred.risk_category, landslide_pred.risk_category)

        district_summaries.append(
            {
                "district": name,
                "latitude": float(info["latitude"]),
                "longitude": float(info["longitude"]),
                "elevation_m": float(info["elevation_m"]),
                "slope_degrees": float(info["slope_degrees"]),
                "river_basin": info.get("river_basin", "Himalayan Basin"),
                "temperature_c": obs.temperature_c,
                "humidity_pct": obs.humidity_pct,
                "condition_text": obs.condition_text,
                "rainfall_1h_mm": r1h,
                "rainfall_6h_mm": r6h,
                "rainfall_24h_mm": r24h,
                "antecedent_rainfall_7d_mm": r7d,
                "soil_moisture_fraction": soil_m,
                "river_discharge_m3s": river_q,
                "river_level_m": river_lvl,
                "river_level_change_1h_m": river_chg,
                "flood_probability": flood_pred.estimated_probability,
                "flood_risk_category": flood_pred.risk_category,
                "landslide_probability": landslide_pred.estimated_probability,
                "landslide_risk_category": landslide_pred.risk_category,
                "operational_level": op_level,
                "data_mode": weather_resp.data_mode,
            }
        )

    resolved_mode = "live" if "live" in modes_seen else "demo"

    # Stale-while-error fallback: if live Open-Meteo batch failed in normal mode, keep serving
    # the last verified live 13-district snapshot for up to 2 hours instead of flashing demo.
    if (
        resolved_mode != "live"
        and weather_service.simulation_mode == "normal"
        and settings.APP_MODE == "live"
        and _districts_live_cache is not None
        and (now_utc - _districts_live_cache[0]).total_seconds() < DISTRICTS_STALE_TTL_SECONDS
    ):
        stale_payload = dict(_districts_live_cache[1])
        stale_payload["cached"] = True
        stale_payload["stale"] = True
        stale_payload["fallback_reason"] = batch_meta.get("fallback_reason")
        stale_payload["data_source_note"] = (
            f"Serving last verified live Open-Meteo telemetry "
            f"(temporary fallback avoided: {batch_meta.get('fallback_reason') or 'upstream error'})."
        )
        return stale_payload

    payload: Dict[str, Any] = {
        "state": "Uttarakhand",
        "total_districts": len(district_summaries),
        "data_mode": resolved_mode,
        "cached": bool(batch_meta.get("cached", False)),
        "stale": bool(batch_meta.get("stale", False)),
        "updated_at": now_utc.isoformat(),
        "districts": district_summaries,
    }
    if batch_meta.get("data_source_note"):
        payload["data_source_note"] = batch_meta["data_source_note"]
    if batch_meta.get("fallback_reason"):
        payload["fallback_reason"] = batch_meta["fallback_reason"]

    # Never poison the live cache with a demo fallback payload
    if weather_service.simulation_mode == "normal" and resolved_mode == "live":
        _districts_live_cache = (now_utc, payload)

    return payload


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
        "hazard_polygons": gis_service.get_hazard_polygons(flood_active, landslide_active),
    }


@router.get("/exposure", response_model=ExposureSummary)
async def get_exposure_summary(
    operational_level: str = Query("NORMAL", description="Current operational threat level")
):
    return gis_service.assess_exposure(operational_level)
