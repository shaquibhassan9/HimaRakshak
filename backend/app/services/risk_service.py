"""
Multi-Hazard Risk Engine combining flood and landslide models
into operational warning levels (NORMAL, WATCH, WARNING, CRITICAL).
"""
import uuid
from datetime import datetime, timezone
from app.schemas import (
    FloodPredictionRequest,
    LandslidePredictionRequest,
    FloodPredictionResponse,
    LandslidePredictionResponse,
    MultiHazardAssessment
)
from app.services.flood_service import flood_service
from app.services.landslide_service import landslide_service
from app.services.weather_service import weather_service
from app.services.routing_service import routing_service
from app.services.gis_service import gis_service

class RiskService:
    async def assess_current_risk(
        self,
        flood_req: FloodPredictionRequest = None,
        landslide_req: LandslidePredictionRequest = None
    ) -> MultiHazardAssessment:
        now = datetime.now(timezone.utc)
        
        # 1. Fetch current weather inputs if not provided explicitly
        weather_resp = await weather_service.get_weather()
        acc = weather_resp.rainfall_accumulations
        r1h = acc.get("rainfall_1h_mm", 0.0)
        r3h = acc.get("rainfall_3h_mm", 0.0)
        r6h = acc.get("rainfall_6h_mm", 0.0)
        r24h = acc.get("rainfall_24h_mm", 0.0)

        # Use real Open-Meteo hydrology/soil/antecedent values when live; otherwise fallback proxies for simulation
        if flood_req is None:
            river_level = acc.get("river_level_m", 3.2 + (r6h / 40.0) * 2.8)
            surge_rate = acc.get("river_level_change_1h_m", max(-0.1, (r1h / 20.0) * 0.9))
            next3h = acc.get("forecast_precip_next3h_mm", r1h * 1.5)
            soil_m = acc.get("soil_moisture_fraction", min(0.98, 0.45 + (r24h / 200.0) * 0.4))
            flood_req = FloodPredictionRequest(
                rainfall_1h_mm=r1h,
                rainfall_3h_mm=r3h,
                rainfall_6h_mm=r6h,
                rainfall_24h_mm=r24h,
                forecast_precip_next3h_mm=round(next3h, 2),
                soil_moisture_fraction=round(soil_m, 4),
                river_level_m=round(river_level, 3),
                river_level_change_1h_m=round(surge_rate, 4),
                elevation_m=1282.0,
                slope_degrees=16.88,
                distance_to_river_m=180.0
            )

        if landslide_req is None:
            antecedent_7d = acc.get("antecedent_rainfall_7d_mm", min(350.0, 90.0 + r24h * 1.8))
            soil_m = acc.get("soil_moisture_fraction", min(0.98, 0.50 + (r24h / 200.0) * 0.4))
            landslide_req = LandslidePredictionRequest(
                rainfall_1h_mm=r1h,
                rainfall_3h_mm=r3h,
                rainfall_6h_mm=r6h,
                rainfall_24h_mm=r24h,
                antecedent_rainfall_7d_mm=round(antecedent_7d, 2),
                soil_moisture_fraction=round(soil_m, 4),
                slope_angle_degrees=16.88,
                elevation_m=1282.0,
                terrain_curvature=-0.0777,
                historical_landslide_density=0.9304
            )

        # 2. Run both machine learning predictions
        flood_resp = flood_service.predict_flood(flood_req)
        landslide_resp = landslide_service.predict_landslide(landslide_req)

        # 3. Determine Operational Level based on transparent multi-hazard rules
        f_cat = flood_resp.risk_category
        l_cat = landslide_resp.risk_category
        closed_roads = routing_service.get_closed_edges()
        has_closures = len(closed_roads) > 0

        reasons: list[str] = []
        actions: list[str] = []

        if f_cat == "Critical" or l_cat == "Critical" or (f_cat == "High" and l_cat == "High") or (has_closures and f_cat in ["High", "Critical"]):
            operational_level = "CRITICAL"
            headline = "CRITICAL MULTI-HAZARD STATE: Immediate Flash-Flood & Slope Failure Danger"
            if f_cat in ["High", "Critical"]:
                reasons.append(f"Flash-flood probability at {flood_resp.estimated_probability:.1%} exceeds critical safety thresholds.")
            if l_cat in ["High", "Critical"]:
                reasons.append(f"Landslide event trigger probability at {landslide_resp.estimated_probability:.1%} indicates imminent slope shearing.")
            if has_closures:
                reasons.append(f"Active roadblock(s) detected: {', '.join([c['name'] for c in closed_roads[:2]])}.")

            actions = [
                "Activate Emergency Operations Center (EOC) Level-3 Protocol.",
                "Halt non-essential vehicular traffic on NH-07 and NH-107 river-level stretches.",
                "Prepare high-ground designated safe havens and deploy SDRF water rescue teams.",
                "Advise riverside settlements to initiate orderly evacuation to terraced shelters."
            ]
        elif f_cat == "High" or l_cat == "High" or (f_cat == "Moderate" and l_cat == "Moderate" and has_closures):
            operational_level = "WARNING"
            headline = "WARNING: Elevated Multi-Hazard Risk Across Valley Corridors"
            if f_cat == "High":
                reasons.append("Sustained rainfall causing rapid river stage rise along Alaknanda.")
            if l_cat == "High":
                reasons.append("High slope pore pressure increases debris flow susceptibility on vulnerable cuts.")
            if has_closures:
                reasons.append("Roadway restrictions in effect along monitored highway sectors.")

            actions = [
                "Issue public warning advisories via local administration channels.",
                "Station JCB excavators and road clearance units at critical choke points.",
                "Inspect high-water marks and inclinometer telemetry on vulnerable slopes.",
                "Confirm readiness of designated shelters and backup generators."
            ]
        elif f_cat == "Moderate" or l_cat == "Moderate":
            operational_level = "WATCH"
            headline = "WATCH: Moderate Hydrological and Slope Instability Advisory"
            reasons.append("Monsoon precipitation accumulation requires heightened situational awareness.")
            actions = [
                "Monitor hourly rain gauges and river gauge stage rates.",
                "Check that emergency communications (SDRF VHF channels) are operational.",
                "Keep emergency transit routes under periodic surveillance."
            ]
        else:
            operational_level = "NORMAL"
            headline = "NORMAL: Environmental and Geotechnical Conditions Within Safe Baselines"
            reasons.append("Discharge rates and slope pore pressures are within stable seasonal ranges.")
            actions = [
                "Routine environmental and hydrological monitoring in effect.",
                "Maintain road network sensors and designated shelter inventory."
            ]

        # Calculate affected settlements
        loc_features = gis_service.get_locations().get("features", [])
        if operational_level == "CRITICAL":
            affected_count = len(loc_features)
        elif operational_level == "WARNING":
            affected_count = max(4, len(loc_features) // 2)
        elif operational_level == "WATCH":
            affected_count = 2
        else:
            affected_count = 0

        disclaimer = (
            "OPERATIONAL ADVISORY NOTICE: This assessment is an automated multi-hazard decision-support calculation. "
            "It does not substitute for official statutory orders issued by the Uttarakhand State Disaster Management Authority "
            "(USDMA) or District Disaster Management Authorities (DDMA)."
        )

        return MultiHazardAssessment(
            assessment_id=f"mha_{uuid.uuid4().hex[:8]}",
            timestamp=now,
            operational_level=operational_level,
            headline=headline,
            flood_risk=flood_resp,
            landslide_risk=landslide_resp,
            active_hazard_reasons=reasons,
            suggested_operational_actions=actions,
            affected_settlements_count=affected_count,
            data_mode=weather_resp.data_mode,
            disclaimer=disclaimer
        )

risk_service = RiskService()
