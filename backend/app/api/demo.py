"""
Demonstration mode control endpoints for end-to-end hackathon presentations.
Provides:
- Heavy Rainfall Cloudburst Simulation
- Road Closure Simulation
- Reset Simulation
"""
from fastapi import APIRouter
from datetime import datetime, timezone
from typing import Dict, Any
from app.schemas import HeavyRainfallSimulationRequest, DemoResetResponse
from app.services.weather_service import weather_service
from app.services.routing_service import routing_service
from app.services.alert_service import alert_service
from app.services.risk_service import risk_service

router = APIRouter(prefix="/demo", tags=["Demonstration Scenarios"])

@router.post("/heavy-rainfall")
async def simulate_heavy_rainfall(req: HeavyRainfallSimulationRequest = HeavyRainfallSimulationRequest()) -> Dict[str, Any]:
    """
    Simulates severe cloudburst weather event.
    Updates backend state, triggers ML predictions, generates draft alert,
    and updates operational risk level.
    """
    weather_service.set_simulation(
        mode=req.scenario_type,
        rainfall_1h=req.rainfall_1h_mm,
        rainfall_6h=req.rainfall_6h_mm,
        river_surge=req.river_level_surge_m
    )
    
    # Assess updated risk
    assessment = await risk_service.assess_current_risk()

    # Inject standard DEMO scenario alerts + auto-generate draft alert
    alert_service.inject_demo_scenario_alerts()
    draft_alert = alert_service.generate_draft_from_hazard(
        hazard_type="MULTI_HAZARD",
        area="Chamoli - Alaknanda Gorge Basin",
        risk_level="CRITICAL",
        reason=f"Severe cloudburst simulated: {req.rainfall_1h_mm} mm/h rain with +{req.river_level_surge_m}m river stage surge.",
        action="Follow official local guidance. Avoid low-lying river channels. Stand by at designated safe havens."
    )
    
    return {
        "status": "SIMULATION_ACTIVE",
        "scenario": req.scenario_type,
        "rainfall_1h_mm": req.rainfall_1h_mm,
        "rainfall_6h_mm": req.rainfall_6h_mm,
        "operational_level": assessment.operational_level,
        "assessment": assessment,
        "generated_draft_alert": draft_alert
    }

@router.post("/road-closure")
def simulate_road_closure(
    edge_id: str = "edge_chamoli_nandaprayag",
    reason: str = "Simulated Debris Flow & Rockfall across NH-07"
) -> Dict[str, Any]:
    """
    Closes a key demonstration road segment to demonstrate dynamic route recalculation.
    """
    routing_service.simulate_closure(edge_id=edge_id, is_closed=True, reason=reason)
    alert_service.inject_demo_scenario_alerts()
    return {
        "status": "ROAD_CLOSED",
        "edge_id": edge_id,
        "closed_road_name": routing_service.road_properties.get(edge_id, {}).get("name", edge_id),
        "reason": reason,
        "active_closures": routing_service.get_closed_edges(),
        "instruction": "Recalculate route to view dynamic detour via MDR-27 Pokhari ridge bypass."
    }

@router.post("/reset", response_model=DemoResetResponse)
def reset_demo() -> DemoResetResponse:
    """
    Resets all simulated states back to baseline normal conditions:
    - Weather returns to normal baseline observations
    - Road network reopens all closed segments
    - Alerts reset to initial baseline demo set
    """
    weather_service.reset_simulation()
    routing_service.reset_closures()
    alert_service.reset_alerts()
    
    return DemoResetResponse(
        status="RESET_SUCCESSFUL",
        message="All simulated hazards, road closures, and draft alerts reset to normal baseline conditions.",
        current_scenario="normal",
        timestamp=datetime.now(timezone.utc)
    )
