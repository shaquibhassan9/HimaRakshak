"""
GIS service for spatial data management, GeoJSON layers, and population exposure assessment.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional
from app.config import settings
from app.schemas import ExposureSummary

class GISService:
    def __init__(self):
        self.locations: Dict[str, Any] = {}
        self.shelters: Dict[str, Any] = {}
        self.roads: Dict[str, Any] = {}
        self.reload_data()

    def reload_data(self):
        """Loads GeoJSON files from disk."""
        if settings.GEOJSON_LOCATIONS_PATH.exists():
            with open(settings.GEOJSON_LOCATIONS_PATH, "r", encoding="utf-8") as f:
                self.locations = json.load(f)
        if settings.GEOJSON_SHELTERS_PATH.exists():
            with open(settings.GEOJSON_SHELTERS_PATH, "r", encoding="utf-8") as f:
                self.shelters = json.load(f)
        if settings.GEOJSON_ROADS_PATH.exists():
            with open(settings.GEOJSON_ROADS_PATH, "r", encoding="utf-8") as f:
                self.roads = json.load(f)

    def get_locations(self) -> Dict[str, Any]:
        return self.locations

    def get_shelters(self) -> Dict[str, Any]:
        return self.shelters

    def get_roads(self) -> Dict[str, Any]:
        return self.roads

    def get_hazard_polygons(self, flood_active: bool = False, landslide_active: bool = False) -> Dict[str, Any]:
        """
        Returns GeoJSON polygon overlays representing simulated high-risk flood inundation
        along the Alaknanda/Mandakini river channels and steep slope landslide hazard corridors.
        Explicitly flagged as demonstration geometry.
        """
        # Flood Inundation Buffer Polygon along Chamoli-Nandaprayag gorge
        flood_feature = {
            "type": "Feature",
            "id": "hazard_flood_inundation_zone",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [79.325, 30.405],
                    [79.335, 30.402],
                    [79.328, 30.365],
                    [79.323, 30.328],
                    [79.272, 30.293],
                    [79.225, 30.258],
                    [79.215, 30.262],
                    [79.265, 30.298],
                    [79.315, 30.332],
                    [79.320, 30.370],
                    [79.325, 30.405]
                ]]
            },
            "properties": {
                "hazard_type": "FLASH_FLOOD_INUNDATION",
                "risk_level": "CRITICAL" if flood_active else "MODERATE",
                "description": "Simulated Alaknanda riverbed inundation corridor (+4.5m stage buffer)",
                "water_depth_est_m": 3.8 if flood_active else 1.2,
                "is_demonstration_geometry": True
            }
        }

        # Landslide Hazard Zone Polygon on steep scarp between Helang & Pipalkoti
        landslide_feature = {
            "type": "Feature",
            "id": "hazard_landslide_susceptibility_zone",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [79.520, 30.535],
                    [79.530, 30.525],
                    [79.480, 30.478],
                    [79.435, 30.428],
                    [79.420, 30.435],
                    [79.470, 30.490],
                    [79.520, 30.535]
                ]]
            },
            "properties": {
                "hazard_type": "DEBRIS_FLOW_SLOPE_INSTABILITY",
                "risk_level": "CRITICAL" if landslide_active else "HIGH",
                "slope_angle_deg": 38.5,
                "description": "Steep metamorphic dip-slope scarp with active talus accumulation",
                "is_demonstration_geometry": True
            }
        }

        features = []
        if flood_active:
            features.append(flood_feature)
        if landslide_active:
            features.append(landslide_feature)
            
        return {
            "type": "FeatureCollection",
            "features": features,
            "metadata": {
                "description": "Demonstration hazard zone spatial envelopes",
                "disclaimer": "Simulated spatial polygons for SIH hackathon visualization only."
            }
        }

    def assess_exposure(self, operational_level: str = "NORMAL") -> ExposureSummary:
        """
        Calculates exposure metrics across settlements, population, and infrastructure.
        Distinguishes clearly between exposed population and casualties.
        """
        now = datetime.now(timezone.utc)
        features = self.locations.get("features", [])
        
        # Determine how many settlements are in elevated threat zones based on level
        if operational_level in ["CRITICAL", "WARNING"]:
            exposed_features = features  # All corridor settlements monitored
            high_risk_cutoff = 0
        elif operational_level == "WATCH":
            exposed_features = features[:5]
            high_risk_cutoff = 1
        else:
            exposed_features = features[:2]
            high_risk_cutoff = 2

        total_pop = sum(f.get("properties", {}).get("population", 0) for f in exposed_features)
        vulnerable_pop = sum(f.get("properties", {}).get("vulnerable_pop", 0) for f in exposed_features)
        
        details = []
        for feat in features:
            props = feat.get("properties", {})
            dist_river = props.get("distance_to_river_m", 200)
            slope = props.get("slope_degrees", 20)
            
            # Local exposure score
            if operational_level == "CRITICAL":
                local_threat = "CRITICAL" if dist_river < 120 or slope > 30 else "HIGH"
            elif operational_level == "WARNING":
                local_threat = "HIGH" if dist_river < 100 else "MODERATE"
            else:
                local_threat = "LOW"

            details.append({
                "settlement_id": props.get("id"),
                "name": props.get("name"),
                "population": props.get("population"),
                "vulnerable_pop": props.get("vulnerable_pop"),
                "elevation_m": props.get("elevation_m"),
                "local_threat": local_threat,
                "distance_to_river_m": dist_river,
                "slope_degrees": slope,
                "recommended_shelter_id": props.get("primary_shelter_id")
            })

        shelters_count = len(self.shelters.get("features", []))

        return ExposureSummary(
            timestamp=now,
            region="Uttarakhand - Chamoli / Alaknanda Corridor",
            exposed_villages_count=len(exposed_features),
            total_population_exposed=total_pop,
            vulnerable_individuals_count=vulnerable_pop,
            critical_infrastructure_count=14,  # Bridges, substations, clinics in corridor
            roads_at_risk_count=4 if operational_level in ["WARNING", "CRITICAL"] else 1,
            shelters_available_count=shelters_count,
            details=details,
            data_freshness="Updated in real-time based on hazard telemetry",
            data_mode="demo",
            disclaimer=(
                "EXPOSURE METRIC NOTICE: Population exposure measures inhabitants within the hazard envelope. "
                "It does not represent expected casualties or mandatory evacuation numbers. "
                "Ground decisions must be made by authorized District Emergency Operations Centers (DEOC)."
            )
        )

gis_service = GISService()
