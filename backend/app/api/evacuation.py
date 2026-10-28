"""
Evacuation routing and dynamic road closure simulation API endpoints.
"""
from fastapi import APIRouter
from typing import List, Dict, Any
from app.schemas import (
    EvacuationRouteRequest,
    EvacuationRouteResponse,
    SimulateRoadClosureRequest
)
from app.services.routing_service import routing_service

router = APIRouter(prefix="/evacuation", tags=["Evacuation & Routing"])

@router.post("/route", response_model=EvacuationRouteResponse)
def calculate_evacuation_route(req: EvacuationRouteRequest):
    return routing_service.calculate_route(req)

@router.post("/simulate-closure")
def simulate_road_closure(req: SimulateRoadClosureRequest) -> Dict[str, Any]:
    routing_service.simulate_closure(req.edge_id, req.is_closed, req.reason)
    return {
        "status": "SUCCESS",
        "edge_id": req.edge_id,
        "is_closed": req.is_closed,
        "reason": req.reason,
        "active_closures": routing_service.get_closed_edges()
    }

@router.get("/closures")
def get_closed_roads() -> List[Dict[str, Any]]:
    return routing_service.get_closed_edges()

@router.post("/reset-closures")
def reset_closures() -> Dict[str, Any]:
    routing_service.reset_closures()
    return {"status": "SUCCESS", "message": "All road closures reset. Road network fully open."}
