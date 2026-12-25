"""
Evacuation routing and dynamic road closure simulation API endpoints.
Supports both POST and GET /api/evacuation/route for all 13 Uttarakhand
districts (dist_*) and Chamoli/Rudraprayag corridor villages (vil_*),
incorporating live Open-Meteo Flood & Landslide risk scores.
"""

from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, Query

from app.api.hazards import get_districts_live
from app.schemas import (
    EvacuationRouteRequest,
    EvacuationRouteResponse,
    SimulateRoadClosureRequest,
)
from app.services.alert_service import alert_service
from app.services.gis_service import gis_service
from app.services.risk_service import risk_service
from app.services.routing_service import routing_service
from app.services.weather_service import weather_service

router = APIRouter(prefix="/evacuation", tags=["Evacuation & Routing"])


async def _get_live_risk_for_node(start_node_id: str) -> Tuple[float, float]:
    """
    Fetch latest live Open-Meteo flood and landslide probabilities for the
    requested district or corridor village so Dijkstra weights hazardous roads higher.
    """
    try:
        if start_node_id.startswith("dist_"):
            # Look up the matching district inside the cached 13-district live payload
            target_district = None
            for feat in gis_service.get_locations().get("features", []):
                if feat.get("id") == start_node_id:
                    target_district = feat.get("properties", {}).get("district")
                    break

            districts_payload = await get_districts_live()
            for d in districts_payload.get("districts", []):
                if d.get("district") == target_district or f"dist_{str(d.get('district', '')).lower().replace(' ', '_')}" == start_node_id:
                    return (
                        float(d.get("flood_probability", 0.0)),
                        float(d.get("landslide_probability", 0.0)),
                    )

        # Fallback for corridor villages (vil_*) or unmatched nodes: use regional risk assessment
        assessment = await risk_service.assess_current_risk()
        return (
            float(assessment.flood_risk.estimated_probability),
            float(assessment.landslide_risk.estimated_probability),
        )
    except Exception:
        return (0.0, 0.0)


@router.post("/route", response_model=EvacuationRouteResponse)
async def calculate_evacuation_route(req: EvacuationRouteRequest):
    live_flood_prob, live_landslide_prob = await _get_live_risk_for_node(req.start_node_id)
    return routing_service.calculate_route(
        req,
        live_flood_prob=live_flood_prob,
        live_landslide_prob=live_landslide_prob,
    )


@router.get("/route", response_model=EvacuationRouteResponse)
async def get_evacuation_route(
    start_node_id: str = Query(..., description="Origin node ID (e.g. dist_chamoli or vil_chamoli)"),
    destination_shelter_id: Optional[str] = Query(None, description="Optional target shelter ID"),
    avoid_closed_roads: bool = Query(True, description="Avoid closed/blocked roads"),
):
    req = EvacuationRouteRequest(
        start_node_id=start_node_id,
        destination_shelter_id=destination_shelter_id,
        avoid_closed_roads=avoid_closed_roads,
    )
    live_flood_prob, live_landslide_prob = await _get_live_risk_for_node(start_node_id)
    return routing_service.calculate_route(
        req,
        live_flood_prob=live_flood_prob,
        live_landslide_prob=live_landslide_prob,
    )


@router.post("/simulate-closure")
def simulate_road_closure(req: SimulateRoadClosureRequest) -> Dict[str, Any]:
    routing_service.simulate_closure(req.edge_id, req.is_closed, req.reason)
    if req.is_closed:
        alert_service.inject_demo_scenario_alerts()
    return {
        "status": "SUCCESS",
        "edge_id": req.edge_id,
        "is_closed": req.is_closed,
        "reason": req.reason,
        "active_closures": routing_service.get_closed_edges(),
    }


@router.get("/closures")
def get_closed_roads() -> List[Dict[str, Any]]:
    return routing_service.get_closed_edges()


@router.post("/reset-closures")
def reset_closures() -> Dict[str, Any]:
    routing_service.reset_closures()
    if weather_service.simulation_mode == "normal":
        alert_service.reset_alerts()
    return {"status": "SUCCESS", "message": "All road closures reset. Road network fully open."}
