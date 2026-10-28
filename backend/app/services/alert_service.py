"""
Alert Management Service for handling disaster advisories,
Common Alerting Protocol (CAP) preview, draft generation, and review lifecycle.
"""
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from app.schemas import AlertItem, AlertStatusUpdate

class AlertService:
    def __init__(self):
        self.alerts: List[AlertItem] = []
        self._init_sample_alerts()

    def _init_sample_alerts(self):
        now = datetime.now(timezone.utc)
        self.alerts = [
            AlertItem(
                alert_id="ALT-2026-CHM-001",
                created_at=now,
                hazard_type="MULTI_HAZARD",
                geographic_area="Chamoli - Alaknanda Valley Basin",
                risk_category="WARNING",
                source="HimaRakshak Automated ML Risk Engine",
                reason="Sustained rainfall exceeding 45mm/6h coupled with rising Alaknanda river stage (+1.2m).",
                recommended_action="Prepare high-ground shelters. Pre-position SDRF search & rescue personnel.",
                verification_status="APPROVED",
                alert_status="ACTIVE",
                data_mode="demo",
                is_simulated=True
            ),
            AlertItem(
                alert_id="ALT-2026-CHM-002",
                created_at=now,
                hazard_type="LANDSLIDE",
                geographic_area="Helang - Pipalkoti Highway Sector (NH-07)",
                risk_category="CRITICAL",
                source="Geotechnical Slope Model & Rainfall Trigger Threshold",
                reason="Intense precipitation saturated steep debris talus (>35° gradient). High probability of slope collapse.",
                recommended_action="Halt heavy vehicle movement. Divert light traffic via secondary ridge bypass.",
                verification_status="PUBLISHED",
                alert_status="ACTIVE",
                data_mode="demo",
                is_simulated=True
            )
        ]

    def get_all_alerts(self) -> List[AlertItem]:
        return sorted(self.alerts, key=lambda x: x.created_at, reverse=True)

    def get_alert_by_id(self, alert_id: str) -> Optional[AlertItem]:
        for a in self.alerts:
            if a.alert_id == alert_id:
                return a
        return None

    def create_alert(self, alert: AlertItem) -> AlertItem:
        self.alerts.append(alert)
        return alert

    def update_alert_status(self, alert_id: str, update: AlertStatusUpdate) -> Optional[AlertItem]:
        for a in self.alerts:
            if a.alert_id == alert_id:
                a.verification_status = update.verification_status
                if update.verification_status == "RESOLVED":
                    a.alert_status = "RESOLVED"
                elif update.verification_status in ["APPROVED", "PUBLISHED"]:
                    a.alert_status = "ACTIVE"
                return a
        return None

    def generate_draft_from_hazard(
        self,
        hazard_type: str,
        area: str,
        risk_level: str,
        reason: str,
        action: str
    ) -> AlertItem:
        now = datetime.now(timezone.utc)
        alert_id = f"ALT-2026-DRAFT-{uuid.uuid4().hex[:6].upper()}"
        new_alert = AlertItem(
            alert_id=alert_id,
            created_at=now,
            hazard_type=hazard_type,
            geographic_area=area,
            risk_category=risk_level,
            source="HimaRakshak Early Warning Multi-Hazard Assessment Engine",
            reason=reason,
            recommended_action=action,
            verification_status="DRAFT",
            alert_status="DRAFT",
            data_mode="demo",
            is_simulated=True
        )
        self.alerts.insert(0, new_alert)
        return new_alert

    def reset_alerts(self):
        self._init_sample_alerts()

alert_service = AlertService()
