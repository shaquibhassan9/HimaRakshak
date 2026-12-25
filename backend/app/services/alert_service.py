"""
Alert Management Service for handling disaster advisories,
Common Alerting Protocol (CAP) preview, draft generation, and live district alerts.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set

from app.config import settings
from app.schemas import AlertItem, AlertStatusUpdate


class AlertService:
    def __init__(self):
        self.alerts: List[AlertItem] = []
        self.resolved_live_ids: Set[str] = set()
        # Only pre-seed demo alerts at startup if running in demo mode
        if settings.APP_MODE != "live":
            self.inject_demo_scenario_alerts()

    def inject_demo_scenario_alerts(self) -> None:
        """
        Inject the standard DEMO scenario alerts (ALT-2026-CHM-001 and ALT-2026-CHM-002)
        when a demonstration simulation (Simulate Cloudburst / Simulate Road Block) is triggered.
        Avoids duplicate insertion if already present.
        """
        now = datetime.now(timezone.utc)
        existing_ids = {a.alert_id for a in self.alerts}

        demo_alerts = [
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
                is_simulated=True,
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
                is_simulated=True,
            ),
        ]

        for item in demo_alerts:
            if item.alert_id not in existing_ids:
                self.alerts.append(item)

    def build_live_district_alerts(self, districts_payload: Dict[str, Any]) -> List[AlertItem]:
        """
        Convert any district in GET /api/hazards/districts-live whose operational_level
        is WARNING or CRITICAL into a LIVE AlertItem (tagged data_mode='live', is_simulated=False).
        Never emit live alerts from demo-fallback payloads.
        """
        if str(districts_payload.get("data_mode", "")).lower() != "live":
            return []

        now = datetime.now(timezone.utc)
        live_alerts: List[AlertItem] = []

        for d in districts_payload.get("districts", []):
            if str(d.get("data_mode", "")).lower() != "live":
                continue
            level = str(d.get("operational_level", "NORMAL")).upper()
            if level not in ("WARNING", "CRITICAL"):
                continue

            district_name = str(d.get("district", "Uttarakhand"))
            slug = district_name.upper().replace(" ", "_")
            alert_id = f"ALT-LIVE-{slug}"
            if alert_id in self.resolved_live_ids:
                continue

            flood_prob = float(d.get("flood_probability", 0.0))
            slide_prob = float(d.get("landslide_probability", 0.0))
            flood_cat = str(d.get("flood_risk_category", "Low"))
            slide_cat = str(d.get("landslide_risk_category", "Low"))
            rain_24h = float(d.get("rainfall_24h_mm", 0.0))
            river_lvl = float(d.get("river_level_m", 0.0))

            flood_elevated = flood_cat in ("High", "Critical")
            slide_elevated = slide_cat in ("High", "Critical")
            if flood_elevated and slide_elevated:
                hazard_type = "MULTI_HAZARD"
            elif flood_elevated:
                hazard_type = "FLASH_FLOOD"
            else:
                hazard_type = "LANDSLIDE"

            reason = (
                f"Live Open-Meteo & ML assessment triggered {level} tier in {district_name}: "
                f"Flood probability {flood_prob:.0%} ({flood_cat}), Landslide probability {slide_prob:.0%} ({slide_cat}), "
                f"24h rainfall {rain_24h:.1f} mm, river stage {river_lvl:.2f} m."
            )
            action = (
                f"Activate DDMA {district_name} alert protocol. Monitor high-risk riverbanks/slopes and "
                f"prepare designated elevated safe havens."
            )

            live_alerts.append(
                AlertItem(
                    alert_id=alert_id,
                    created_at=now,
                    hazard_type=hazard_type,
                    geographic_area=f"{district_name} District ({d.get('river_basin', 'Uttarakhand')})",
                    risk_category=level,
                    source="HimaRakshak Live Open-Meteo & ML Risk Engine",
                    reason=reason,
                    recommended_action=action,
                    verification_status="PUBLISHED",
                    alert_status="ACTIVE",
                    data_mode="live",
                    is_simulated=False,
                )
            )

        return live_alerts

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

        if alert_id.startswith("ALT-LIVE-") and update.verification_status == "RESOLVED":
            self.resolved_live_ids.add(alert_id)
            return AlertItem(
                alert_id=alert_id,
                created_at=datetime.now(timezone.utc),
                hazard_type="MULTI_HAZARD",
                geographic_area=alert_id.replace("ALT-LIVE-", "").replace("_", " ").title(),
                risk_category="WARNING",
                source="HimaRakshak Live Open-Meteo & ML Risk Engine",
                reason="Live advisory marked resolved by operator.",
                recommended_action="Continue routine live monitoring.",
                verification_status="RESOLVED",
                alert_status="RESOLVED",
                data_mode="live",
                is_simulated=False,
            )
        return None

    def generate_draft_from_hazard(
        self,
        hazard_type: str,
        area: str,
        risk_level: str,
        reason: str,
        action: str,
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
            is_simulated=True,
        )
        self.alerts.insert(0, new_alert)
        return new_alert

    def reset_alerts(self) -> None:
        """Clear simulated/draft alerts; in demo mode re-seed baseline samples, in live mode stay clean."""
        self.alerts = []
        self.resolved_live_ids.clear()
        if settings.APP_MODE != "live":
            self.inject_demo_scenario_alerts()


alert_service = AlertService()
