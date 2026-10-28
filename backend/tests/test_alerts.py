"""
Tests for Alert Management and CAP drafting lifecycle.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_alerts_lifecycle():
    # 1. Fetch initial alerts
    resp = client.get("/api/alerts")
    assert resp.status_code == 200
    alerts = resp.json()
    assert len(alerts) >= 2
    
    # 2. Preview draft alert
    draft_resp = client.post("/api/alerts/preview", params={
        "hazard_type": "FLASH_FLOOD",
        "area": "Gauchar - Alaknanda Basin",
        "risk_level": "WARNING",
        "reason": "River stage surging at 1.4 m/h upstream",
        "action": "Move livestock and low terrace vehicles to higher ground"
    })
    assert draft_resp.status_code == 200
    draft_data = draft_resp.json()
    assert draft_data["verification_status"] == "DRAFT"
    alert_id = draft_data["alert_id"]
    
    # 3. Update verification status to APPROVED
    patch_resp = client.patch(f"/api/alerts/{alert_id}", json={
        "verification_status": "APPROVED"
    })
    assert patch_resp.status_code == 200
    assert patch_resp.json()["verification_status"] == "APPROVED"
    assert patch_resp.json()["alert_status"] == "ACTIVE"

def test_demo_scenarios_and_reset():
    # 1. Trigger heavy rainfall simulation
    sim_resp = client.post("/api/demo/heavy-rainfall", json={
        "scenario_type": "heavy_cloudburst",
        "rainfall_1h_mm": 65.0,
        "rainfall_6h_mm": 145.0,
        "river_level_surge_m": 2.5
    })
    assert sim_resp.status_code == 200
    sim_data = sim_resp.json()
    assert sim_data["operational_level"] in ["WARNING", "CRITICAL"]
    assert "generated_draft_alert" in sim_data
    
    # 2. Reset simulation
    reset_resp = client.post("/api/demo/reset")
    assert reset_resp.status_code == 200
    assert reset_resp.json()["status"] == "RESET_SUCCESSFUL"
