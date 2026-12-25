"""
Tests for Alert Management, live-mode default alerts, and demo simulation lifecycle.
"""
from fastapi.testclient import TestClient
from app.main import app
from app.services.alert_service import alert_service

client = TestClient(app)


def test_alerts_lifecycle():
    # Ensure clean live state at start of test
    client.post("/api/demo/reset")

    # 1. In live mode with no simulation active, no pre-seeded DEMO alerts appear
    resp = client.get("/api/alerts")
    assert resp.status_code == 200
    alerts = resp.json()
    demo_ids = {a["alert_id"] for a in alerts if a["is_simulated"]}
    assert "ALT-2026-CHM-001" not in demo_ids
    assert "ALT-2026-CHM-002" not in demo_ids
    for a in alerts:
        assert a["data_mode"] == "live"
        assert a["risk_category"] in ["WARNING", "CRITICAL"]

    # 2. Preview draft alert
    draft_resp = client.post(
        "/api/alerts/preview",
        params={
            "hazard_type": "FLASH_FLOOD",
            "area": "Gauchar - Alaknanda Basin",
            "risk_level": "WARNING",
            "reason": "River stage surging at 1.4 m/h upstream",
            "action": "Move livestock and low terrace vehicles to higher ground",
        },
    )
    assert draft_resp.status_code == 200
    draft_data = draft_resp.json()
    assert draft_data["verification_status"] == "DRAFT"
    alert_id = draft_data["alert_id"]

    # 3. Update verification status to APPROVED
    patch_resp = client.patch(
        f"/api/alerts/{alert_id}",
        json={"verification_status": "APPROVED"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["verification_status"] == "APPROVED"
    assert patch_resp.json()["alert_status"] == "ACTIVE"

    # Clean up preview draft
    client.post("/api/demo/reset")


def test_demo_scenarios_and_reset():
    # 1. Trigger heavy rainfall simulation -> injects ALT-2026-CHM-001 / CHM-002 + draft
    sim_resp = client.post(
        "/api/demo/heavy-rainfall",
        json={
            "scenario_type": "heavy_cloudburst",
            "rainfall_1h_mm": 65.0,
            "rainfall_6h_mm": 145.0,
            "river_level_surge_m": 2.5,
        },
    )
    assert sim_resp.status_code == 200
    sim_data = sim_resp.json()
    assert sim_data["operational_level"] in ["WARNING", "CRITICAL"]
    assert "generated_draft_alert" in sim_data

    alerts_during_sim = client.get("/api/alerts").json()
    sim_ids = {a["alert_id"] for a in alerts_during_sim}
    assert "ALT-2026-CHM-001" in sim_ids
    assert "ALT-2026-CHM-002" in sim_ids

    # 2. Reset simulation -> clears DEMO alerts back to live mode
    reset_resp = client.post("/api/demo/reset")
    assert reset_resp.status_code == 200
    assert reset_resp.json()["status"] == "RESET_SUCCESSFUL"

    alerts_after_reset = client.get("/api/alerts").json()
    reset_ids = {a["alert_id"] for a in alerts_after_reset}
    assert "ALT-2026-CHM-001" not in reset_ids
    assert "ALT-2026-CHM-002" not in reset_ids

    # 3. Trigger road closure simulation -> also injects DEMO alerts, reset clears them
    road_resp = client.post("/api/demo/road-closure")
    assert road_resp.status_code == 200
    road_alert_ids = {a["alert_id"] for a in client.get("/api/alerts").json()}
    assert "ALT-2026-CHM-001" in road_alert_ids
    assert "ALT-2026-CHM-002" in road_alert_ids

    client.post("/api/demo/reset")
    final_ids = {a["alert_id"] for a in client.get("/api/alerts").json()}
    assert "ALT-2026-CHM-001" not in final_ids
    assert "ALT-2026-CHM-002" not in final_ids


def test_demo_fallback_never_emits_live_alerts():
    # Payload marked data_mode="demo" (e.g. Open-Meteo offline fallback) must produce 0 ALT-LIVE alerts
    demo_payload = {
        "data_mode": "demo",
        "districts": [
            {
                "district": "Chamoli",
                "operational_level": "CRITICAL",
                "data_mode": "demo",
                "flood_probability": 0.92,
                "landslide_probability": 0.88,
                "flood_risk_category": "Critical",
                "landslide_risk_category": "Critical",
                "rainfall_24h_mm": 48.0,
                "river_level_m": 4.2,
            }
        ],
    }
    assert alert_service.build_live_district_alerts(demo_payload) == []

    # Mixed payload: only districts with data_mode="live" may generate ALT-LIVE alerts
    mixed_payload = {
        "data_mode": "live",
        "districts": [
            {
                "district": "Chamoli",
                "operational_level": "CRITICAL",
                "data_mode": "demo",
                "flood_probability": 0.92,
                "landslide_probability": 0.88,
                "flood_risk_category": "Critical",
                "landslide_risk_category": "Critical",
                "rainfall_24h_mm": 48.0,
                "river_level_m": 4.2,
            }
        ],
    }
    assert alert_service.build_live_district_alerts(mixed_payload) == []
