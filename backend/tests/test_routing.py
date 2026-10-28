"""
Tests for NetworkX evacuation routing, Dijkstra pathfinding,
dynamic road closure simulation, and NO SAFE ROUTE protocol.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_evacuation_routing_baseline():
    # Route from Joshimath down to Pipalkoti shelter
    payload = {
        "start_node_id": "vil_joshimath",
        "destination_shelter_id": "shelter_pipalkoti_gmvn"
    }
    response = client.post("/api/evacuation/route", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ROUTE_FOUND"
    assert data["total_distance_km"] > 0
    assert len(data["path_nodes"]) >= 2
    assert "vil_helang" in data["path_nodes"]
    assert len(data["waypoints"]) > 0

def test_dynamic_road_closure_and_rerouting():
    # 1. Route from Chamoli to Karnaprayag initially finds a valid route
    init_resp = client.post("/api/evacuation/route", json={
        "start_node_id": "vil_chamoli",
        "destination_shelter_id": "shelter_karnaprayag_inter"
    })
    assert init_resp.status_code == 200
    init_path = init_resp.json()["path_nodes"]
    
    # 2. Simulate closure of the currently selected road segment
    # Close ridge bypass to force canyon route, or close canyon to force bypass
    closed_edge = "edge_chamoli_pokhari_karnaprayag"
    closure_resp = client.post("/api/evacuation/simulate-closure", json={
        "edge_id": closed_edge,
        "is_closed": True,
        "reason": "Massive Rockfall blocking both lanes"
    })
    assert closure_resp.status_code == 200
    
    # Recalculate route
    route_resp = client.post("/api/evacuation/route", json={
        "start_node_id": "vil_chamoli",
        "destination_shelter_id": "shelter_karnaprayag_inter"
    })
    assert route_resp.status_code == 200
    data = route_resp.json()
    assert data["status"] == "ROUTE_FOUND"
    assert "vil_nandaprayag" in data["path_nodes"]
    assert len(data["closed_roads_encountered"]) > 0

    # 3. Clean up by resetting closures
    reset_resp = client.post("/api/evacuation/reset-closures")
    assert reset_resp.status_code == 200

def test_no_safe_route_trigger():
    # Close ALL exits from Helang (north to Joshimath and south to Pipalkoti)
    client.post("/api/evacuation/simulate-closure", json={
        "edge_id": "edge_joshimath_helang",
        "is_closed": True,
        "reason": "Debris Flow"
    })
    client.post("/api/evacuation/simulate-closure", json={
        "edge_id": "edge_helang_pipalkoti",
        "is_closed": True,
        "reason": "Bridge Washed Out"
    })
    
    # Request route from severed Helang to Karnaprayag shelter
    trapped_resp = client.post("/api/evacuation/route", json={
        "start_node_id": "vil_helang",
        "destination_shelter_id": "shelter_karnaprayag_inter"
    })
    assert trapped_resp.status_code == 200
    trapped_data = trapped_resp.json()
    assert trapped_data["status"] == "NO_SAFE_ROUTE"
    assert "VERTICAL EVACUATION" in trapped_data["emergency_guidance"]

    # Reset closures
    client.post("/api/evacuation/reset-closures")
