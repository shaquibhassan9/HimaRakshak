"""
Alert Management API endpoints.
In live mode (when no demo simulation is active), dynamically surfaces any
Uttarakhand district at WARNING or CRITICAL risk from GET /api/hazards/districts-live.
"""

from typing import Dict, List

from fastapi import APIRouter, HTTPException

from app.api.hazards import get_districts_live
from app.config import settings
from app.schemas import AlertItem, AlertStatusUpdate
from app.services.alert_service import alert_service
from app.services.routing_service import routing_service
from app.services.weather_service import weather_service

router = APIRouter(prefix="/alerts", tags=["Alerts & Warnings"])


@router.get("", response_model=List[AlertItem])
async def list_alerts():
    sim_active = (
        weather_service.simulation_mode != "normal"
        or len(routing_service.get_closed_edges()) > 0
    )

    if settings.APP_MODE == "live" and not sim_active:
        live_alerts: List[AlertItem] = []
        try:
            districts_payload = await get_districts_live()
            live_alerts = alert_service.build_live_district_alerts(districts_payload)
        except Exception as exc:
            print(f"[WARN] Could not fetch live district alerts: {exc}")

        # Include any manually previewed CAP drafts alongside live WARNING/CRITICAL alerts
        manual_alerts = [
            a for a in alert_service.get_all_alerts()
            if a.alert_id not in ("ALT-2026-CHM-001", "ALT-2026-CHM-002")
        ]
        combined = live_alerts + manual_alerts
        return sorted(combined, key=lambda x: x.created_at, reverse=True)

    return alert_service.get_all_alerts()


@router.post("/preview", response_model=AlertItem)
def preview_alert(
    hazard_type: str = "FLASH_FLOOD",
    area: str = "Chamoli Gorge - Alaknanda Basin",
    risk_level: str = "CRITICAL",
    reason: str = "Intense 65mm/h cloudburst causing flash surge in upper catchment.",
    action: str = "Immediate evacuation to terraced relief shelters. Avoid low bridges.",
):
    return alert_service.generate_draft_from_hazard(
        hazard_type=hazard_type,
        area=area,
        risk_level=risk_level,
        reason=reason,
        action=action,
    )


@router.patch("/{alert_id}", response_model=AlertItem)
def update_alert(alert_id: str, update: AlertStatusUpdate):
    updated = alert_service.update_alert_status(alert_id, update)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Alert with id {alert_id} not found")
    return updated


@router.post("/reset")
def reset_alerts() -> Dict[str, str]:
    alert_service.reset_alerts()
    msg = (
        "Simulated alerts cleared. Live monitoring active."
        if settings.APP_MODE == "live"
        else "Alerts reset to initial baseline demo set."
    )
    return {"status": "SUCCESS", "message": msg}
