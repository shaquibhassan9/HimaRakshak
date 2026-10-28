"""
Tests for ML hazard prediction endpoints (Flood and Landslide).
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_flood_prediction_normal():
    payload = {
        "rainfall_1h_mm": 5.0,
        "rainfall_3h_mm": 12.0,
        "rainfall_6h_mm": 20.0,
        "rainfall_24h_mm": 35.0,
        "forecast_precip_next3h_mm": 6.0,
        "soil_moisture_fraction": 0.40,
        "river_level_m": 2.8,
        "river_level_change_1h_m": 0.1,
        "elevation_m": 1200.0,
        "slope_degrees": 20.0,
        "distance_to_river_m": 250.0
    }
    response = client.post("/api/predict/flood", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 0.0 <= data["estimated_probability"] <= 1.0
    assert data["risk_category"] in ["Low", "Moderate"]
    assert "contributing_features" in data
    assert len(data["contributing_features"]) > 0
    assert "limitations" in data

def test_flood_prediction_extreme():
    payload = {
        "rainfall_1h_mm": 65.0,
        "rainfall_3h_mm": 110.0,
        "rainfall_6h_mm": 155.0,
        "rainfall_24h_mm": 210.0,
        "forecast_precip_next3h_mm": 40.0,
        "soil_moisture_fraction": 0.95,
        "river_level_m": 8.5,
        "river_level_change_1h_m": 2.1,
        "elevation_m": 850.0,
        "slope_degrees": 28.0,
        "distance_to_river_m": 35.0
    }
    response = client.post("/api/predict/flood", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["estimated_probability"] >= 0.70
    assert data["risk_category"] in ["High", "Critical"]

def test_landslide_prediction_normal():
    payload = {
        "rainfall_1h_mm": 4.0,
        "rainfall_3h_mm": 10.0,
        "rainfall_6h_mm": 18.0,
        "rainfall_24h_mm": 30.0,
        "antecedent_rainfall_7d_mm": 45.0,
        "soil_moisture_fraction": 0.45,
        "slope_angle_degrees": 18.0,
        "elevation_m": 1200.0,
        "terrain_curvature": 0.05,
        "historical_landslide_density": 0.15
    }
    response = client.post("/api/predict/landslide", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 0.0 <= data["estimated_probability"] <= 1.0
    assert data["risk_category"] in ["Low", "Moderate"]
    assert "susceptibility_score" in data

def test_landslide_prediction_extreme():
    payload = {
        "rainfall_1h_mm": 70.0,
        "rainfall_3h_mm": 120.0,
        "rainfall_6h_mm": 165.0,
        "rainfall_24h_mm": 225.0,
        "antecedent_rainfall_7d_mm": 280.0,
        "soil_moisture_fraction": 0.95,
        "slope_angle_degrees": 42.0,
        "elevation_m": 1600.0,
        "terrain_curvature": 0.30,
        "historical_landslide_density": 0.80
    }
    response = client.post("/api/predict/landslide", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["estimated_probability"] >= 0.70
    assert data["risk_category"] in ["High", "Critical"]

def test_models_info():
    response = client.get("/api/predict/models-info")
    assert response.status_code == 200
    data = response.json()
    assert "flood_model" in data
    assert "landslide_model" in data
    assert "test_metrics" in data["flood_model"]
    assert "test_metrics" in data["landslide_model"]
