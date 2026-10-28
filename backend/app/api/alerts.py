"""
Alert Management API endpoints.
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.schemas import AlertItem, AlertStatusUpdate
from app.services.alert_service import alert_service

router = APIRouter(prefix="/alerts", tags=["Alerts & Warnings"])

@router.get("", response_model=List[AlertItem])
def list_alerts():
    return alert_service.get_all_alerts()

@router.post("/preview", response_model=AlertItem)
def preview_alert(
    hazard_type: str = "FLASH_FLOOD",
    area: str = "Chamoli Gorge - Alaknanda Basin",
    risk_level: str = "CRITICAL",
    reason: str = "Intense 65mm/h cloudburst causing flash surge in upper catchment.",
    action: str = "Immediate evacuation to terraced relief shelters. Avoid low bridges."
):
    return alert_service.generate_draft_from_hazard(
        hazard_type=hazard_type,
        area=area,
        risk_level=risk_level,
        reason=reason,
        action=action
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
    return {"status": "SUCCESS", "message": "Alerts reset to initial baseline demo set."}
