"""
Tests for health check endpoint.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"
    assert "models_loaded" in data
    assert data["models_loaded"]["flood_model"] is True
    assert data["models_loaded"]["landslide_model"] is True
