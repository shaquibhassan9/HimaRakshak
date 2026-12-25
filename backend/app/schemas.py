"""
Pydantic schemas for data validation and API request/response modeling.
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

# ==========================================
# HEALTH & SYSTEM STATUS
# ==========================================
class HealthResponse(BaseModel):
    status: str = Field(..., description="Overall system health status")
    app_name: str
    version: str
    mode: str = Field(..., description="'live' or 'demo'")
    study_region: str
    models_loaded: Dict[str, bool]
    timestamp: datetime
    active_warnings_count: int

# ==========================================
# WEATHER SCHEMAS
# ==========================================
class WeatherObservation(BaseModel):
    timestamp: str
    latitude: float
    longitude: float
    temperature_c: float
    humidity_pct: float
    precipitation_prob_pct: float
    precipitation_amount_mm: float
    wind_speed_kmh: float
    pressure_hpa: Optional[float] = None
    condition_text: str
    source: str
    data_mode: str = Field(..., description="'live' or 'demo'")

class HourlyForecastItem(BaseModel):
    time: str
    temperature_c: float
    precipitation_prob_pct: float
    precipitation_amount_mm: float
    condition_text: str

class WeatherResponse(BaseModel):
    current: WeatherObservation
    forecast_6h: List[HourlyForecastItem]
    rainfall_accumulations: Dict[str, float] = Field(
        ..., description="Accumulations: 1h, 3h, 6h, 24h (mm)"
    )
    data_mode: str
    disclaimer: str
    data_source_note: Optional[str] = None
    fallback_reason: Optional[str] = None

# ==========================================
# ML HAZARD PREDICTION SCHEMAS
# ==========================================
class ContributingFeature(BaseModel):
    feature: str
    label: str
    value: float
    importance: float
    direction: str = Field(..., description="'increases_risk' or 'decreases_risk'")

class FloodPredictionRequest(BaseModel):
    rainfall_1h_mm: float = Field(..., ge=0, le=500)
    rainfall_3h_mm: float = Field(..., ge=0, le=1000)
    rainfall_6h_mm: float = Field(..., ge=0, le=1500)
    rainfall_24h_mm: float = Field(..., ge=0, le=2500)
    forecast_precip_next3h_mm: float = Field(0.0, ge=0)
    soil_moisture_fraction: float = Field(0.65, ge=0.0, le=1.0)
    river_level_m: float = Field(..., ge=0.0)
    river_level_change_1h_m: float = Field(..., ge=-10.0, le=20.0)
    elevation_m: float = Field(1200.0, ge=200, le=8000)
    slope_degrees: float = Field(22.0, ge=0, le=90)
    distance_to_river_m: float = Field(80.0, ge=0)

class FloodPredictionResponse(BaseModel):
    estimated_probability: float = Field(..., ge=0.0, le=1.0)
    risk_category: str = Field(..., description="'Low', 'Moderate', 'High', 'Critical'")
    contributing_features: List[ContributingFeature]
    model_name: str
    model_version: str
    data_source: str
    prediction_timestamp: datetime
    limitations: str
    plain_explanation: str

class LandslidePredictionRequest(BaseModel):
    rainfall_1h_mm: float = Field(..., ge=0)
    rainfall_3h_mm: float = Field(..., ge=0)
    rainfall_6h_mm: float = Field(..., ge=0)
    rainfall_24h_mm: float = Field(..., ge=0)
    antecedent_rainfall_7d_mm: float = Field(120.0, ge=0)
    soil_moisture_fraction: float = Field(0.70, ge=0.0, le=1.0)
    slope_angle_degrees: float = Field(..., ge=0, le=90)
    elevation_m: float = Field(1500.0, ge=200, le=8000)
    terrain_curvature: float = Field(0.12, ge=-5.0, le=5.0)
    historical_landslide_density: float = Field(0.3, ge=0.0, le=1.0)

class LandslidePredictionResponse(BaseModel):
    estimated_probability: float = Field(..., ge=0.0, le=1.0)
    susceptibility_score: float = Field(..., ge=0.0, le=1.0)
    risk_category: str = Field(..., description="'Low', 'Moderate', 'High', 'Critical'")
    contributing_features: List[ContributingFeature]
    model_name: str
    model_version: str
    data_source: str
    prediction_timestamp: datetime
    limitations: str
    plain_explanation: str

# ==========================================
# MULTI-HAZARD RISK ENGINE SCHEMAS
# ==========================================
class MultiHazardAssessment(BaseModel):
    assessment_id: str
    timestamp: datetime
    operational_level: str = Field(..., description="'NORMAL', 'WATCH', 'WARNING', 'CRITICAL'")
    headline: str
    flood_risk: FloodPredictionResponse
    landslide_risk: LandslidePredictionResponse
    active_hazard_reasons: List[str]
    suggested_operational_actions: List[str]
    affected_settlements_count: int
    data_mode: str
    disclaimer: str

# ==========================================
# GIS & EXPOSURE SCHEMAS
# ==========================================
class GeoJSONFeature(BaseModel):
    type: str = "Feature"
    geometry: Dict[str, Any]
    properties: Dict[str, Any]

class GeoJSONFeatureCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[GeoJSONFeature]

class ExposureSummary(BaseModel):
    timestamp: datetime
    region: str
    exposed_villages_count: int
    total_population_exposed: int
    vulnerable_individuals_count: int
    critical_infrastructure_count: int
    roads_at_risk_count: int
    shelters_available_count: int
    details: List[Dict[str, Any]]
    data_freshness: str
    data_mode: str
    disclaimer: str

# ==========================================
# EVACUATION & ROUTING SCHEMAS
# ==========================================
class EvacuationRouteRequest(BaseModel):
    start_node_id: str
    destination_shelter_id: Optional[str] = None
    avoid_closed_roads: bool = True

class RouteSegment(BaseModel):
    edge_id: Optional[str] = None
    from_node: str
    to_node: str
    road_name: str
    distance_km: float
    travel_time_mins: float
    flood_hazard_penalty: float
    landslide_hazard_penalty: float
    is_closed: bool
    closure_reason: Optional[str] = None
    coordinates: List[List[float]]

class EvacuationRouteResponse(BaseModel):
    route_id: str
    status: str = Field(..., description="'ROUTE_FOUND', 'NO_SAFE_ROUTE', 'INSUFFICIENT_DATA'")
    origin_name: str
    destination_name: str
    destination_shelter_id: str
    shelter_capacity: int
    shelter_elevation_m: float
    total_distance_km: float
    estimated_travel_time_mins: float
    overall_safety_rating: str
    path_nodes: List[str]
    waypoints: List[List[float]]
    segments: List[RouteSegment]
    alternative_route_available: bool
    alternative_summary: Optional[Dict[str, Any]] = None
    hazard_warnings: List[str]
    closed_roads_encountered: List[str]
    emergency_guidance: str
    disclaimer: str

class SimulateRoadClosureRequest(BaseModel):
    edge_id: str
    is_closed: bool = True
    reason: str = "Simulated debris flow blockage / slope collapse"

# ==========================================
# ALERTS SCHEMAS
# ==========================================
class AlertItem(BaseModel):
    alert_id: str
    created_at: datetime
    hazard_type: str = Field(..., description="'FLASH_FLOOD', 'LANDSLIDE', 'MULTI_HAZARD'")
    geographic_area: str
    risk_category: str = Field(..., description="'WATCH', 'WARNING', 'CRITICAL'")
    source: str
    reason: str
    recommended_action: str
    verification_status: str = Field(
        ..., description="'DRAFT', 'PENDING_REVIEW', 'APPROVED', 'PUBLISHED', 'RESOLVED'"
    )
    alert_status: str
    data_mode: str
    is_simulated: bool = True

class AlertStatusUpdate(BaseModel):
    verification_status: str

# ==========================================
# DEMO SIMULATION SCHEMAS
# ==========================================
class HeavyRainfallSimulationRequest(BaseModel):
    scenario_type: str = "heavy_cloudburst"  # heavy_cloudburst, extreme_monsoon
    rainfall_1h_mm: float = 65.0
    rainfall_6h_mm: float = 145.0
    river_level_surge_m: float = 2.4

class DemoResetResponse(BaseModel):
    status: str
    message: str
    current_scenario: str
    timestamp: datetime
