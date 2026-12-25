"""
Evacuation Routing Service using NetworkX and Dijkstra's Algorithm.
Supports multi-hazard edge cost weighting, dynamic road closure simulation,
alternative bypass selection, and NO SAFE ROUTE emergency protocols.
"""
import networkx as nx
from typing import Dict, Any, List, Optional, Tuple
from app.services.gis_service import gis_service
from app.schemas import (
    EvacuationRouteRequest,
    EvacuationRouteResponse,
    RouteSegment,
    SimulateRoadClosureRequest
)

class RoutingService:
    def __init__(self):
        self.graph: nx.Graph = nx.Graph()
        self.road_properties: Dict[str, Dict[str, Any]] = {}
        self.closed_edges: set[str] = set()
        self.closure_reasons: Dict[str, str] = {}
        self.build_graph()

    def build_graph(self):
        """Builds NetworkX undirected graph from GeoJSON road features."""
        self.graph.clear()
        self.road_properties.clear()
        
        # Ensure all location nodes are present in the graph
        locations_geojson = gis_service.get_locations()
        for loc in locations_geojson.get("features", []):
            loc_id = loc.get("id")
            if loc_id:
                self.graph.add_node(loc_id)
        
        roads_geojson = gis_service.get_roads()
        features = roads_geojson.get("features", [])
        
        for feat in features:
            props = feat.get("properties", {})
            geom = feat.get("geometry", {})
            coords = geom.get("coordinates", [])
            
            edge_id = props.get("id")
            u = props.get("from_node")
            v = props.get("to_node")
            dist_km = float(props.get("distance_km", 10.0))
            travel_time = float(props.get("base_travel_time_mins", 20.0))
            flood_penalty = float(props.get("flood_hazard_penalty", 0.0))
            landslide_penalty = float(props.get("landslide_hazard_penalty", 0.0))
            is_closed = edge_id in self.closed_edges or props.get("is_closed", False)
            closure_reason = self.closure_reasons.get(edge_id, props.get("closure_reason"))

            self.road_properties[edge_id] = {
                "id": edge_id,
                "name": props.get("name", "Unnamed Road"),
                "from_node": u,
                "to_node": v,
                "distance_km": dist_km,
                "travel_time_mins": travel_time,
                "flood_hazard_penalty": flood_penalty,
                "landslide_hazard_penalty": landslide_penalty,
                "is_closed": is_closed,
                "closure_reason": closure_reason,
                "coordinates": coords
            }

            if not is_closed:
                # Documented multi-hazard impedance formula:
                # impedance = travel_time * (1.0 + 2.0 * flood_penalty + 2.5 * landslide_penalty)
                # Roads through dangerous landslide gorges or rising flood waters have severe penalties
                impedance = travel_time * (1.0 + 2.0 * flood_penalty + 2.5 * landslide_penalty)
                self.graph.add_edge(u, v, weight=impedance, edge_id=edge_id, travel_time=travel_time, distance=dist_km)

    def simulate_closure(self, edge_id: str, is_closed: bool = True, reason: str = "Simulated debris flow"):
        """Marks a road segment as closed and rebuilds the routing graph."""
        if is_closed:
            self.closed_edges.add(edge_id)
            self.closure_reasons[edge_id] = reason
        else:
            self.closed_edges.discard(edge_id)
            self.closure_reasons.pop(edge_id, None)
        self.build_graph()

    def reset_closures(self):
        """Clears all road closures and rebuilds clean graph."""
        self.closed_edges.clear()
        self.closure_reasons.clear()
        self.build_graph()

    def get_closed_edges(self) -> List[Dict[str, Any]]:
        return [
            {
                "edge_id": eid,
                "name": self.road_properties.get(eid, {}).get("name", eid),
                "reason": self.closure_reasons.get(eid, "Road blocked")
            }
            for eid in self.closed_edges
        ]

    def _find_shelter_for_node(self, target_node: str, preferred_shelter_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        shelters_geojson = gis_service.get_shelters()
        features = shelters_geojson.get("features", [])
        
        if preferred_shelter_id:
            for s in features:
                if s.get("id") == preferred_shelter_id:
                    return s

        # Find closest shelter mapped to node
        locations = gis_service.get_locations().get("features", [])
        for loc in locations:
            if loc.get("id") == target_node:
                primary_id = loc.get("properties", {}).get("primary_shelter_id")
                for s in features:
                    if s.get("id") == primary_id:
                        return s
                        
        return features[0] if features else None

    def calculate_route(
        self,
        req: EvacuationRouteRequest,
        live_flood_prob: float = 0.0,
        live_landslide_prob: float = 0.0,
    ) -> EvacuationRouteResponse:
        start_node = req.start_node_id
        
        # 1. Determine destination shelter
        shelter_obj = self._find_shelter_for_node(start_node, req.destination_shelter_id)
        if not shelter_obj:
            return self._build_no_route_response(
                start_node, "No designated shelters available in registry.", []
            )

        shelter_props = shelter_obj.get("properties", {})
        dest_shelter_id = shelter_props.get("id", "unknown")
        dest_shelter_name = shelter_props.get("name", "Designated Safe Haven")
        shelter_capacity = shelter_props.get("capacity", 500)
        shelter_elev = float(shelter_props.get("elevation_m", 1200))

        # Check start node in locations
        locations = gis_service.get_locations().get("features", [])
        origin_name = start_node
        for loc in locations:
            if loc.get("id") == start_node:
                origin_name = loc.get("properties", {}).get("name", start_node)
                break

        # Map every designated shelter (6 Chamoli/Rudraprayag corridor + 11 statewide district havens)
        shelter_to_node_map = {
            "shelter_chamoli_polytechnic": "vil_chamoli",
            "shelter_gauchar_airfield": "vil_gauchar",
            "shelter_karnaprayag_inter": "vil_karnaprayag",
            "shelter_pipalkoti_gmvn": "vil_pipalkoti",
            "shelter_joshimath_ravigram": "vil_joshimath",
            "shelter_rudraprayag_sports": "vil_rudraprayag",
            "shelter_uttarkashi_gyansu": "haven_uttarkashi",
            "shelter_tehri_newtehri": "haven_tehri_garhwal",
            "shelter_pauri_kandoliya": "haven_pauri_garhwal",
            "shelter_dehradun_rajpur": "haven_dehradun",
            "shelter_haridwar_mansadevi": "haven_haridwar",
            "shelter_pithoragarh_chandak": "haven_pithoragarh",
            "shelter_bageshwar_kanda": "haven_bageshwar",
            "shelter_almora_kasar": "haven_almora",
            "shelter_champawat_mayawati": "haven_champawat",
            "shelter_nainital_snowview": "haven_nainital",
            "shelter_usnagar_pantnagar": "haven_udham_singh_nagar",
        }
        dest_node = shelter_to_node_map.get(dest_shelter_id, "vil_chamoli")

        # If start and destination node are identical, already at shelter town
        if start_node == dest_node:
            loc_coords = [79.33, 30.40]
            for loc in locations:
                if loc.get("id") == start_node:
                    loc_coords = loc.get("geometry", {}).get("coordinates", loc_coords)
            
            return EvacuationRouteResponse(
                route_id=f"local_{start_node}",
                status="ROUTE_FOUND",
                origin_name=origin_name,
                destination_name=dest_shelter_name,
                destination_shelter_id=dest_shelter_id,
                shelter_capacity=shelter_capacity,
                shelter_elevation_m=shelter_elev,
                total_distance_km=0.5,
                estimated_travel_time_mins=5.0,
                overall_safety_rating="RECOMMENDED_SAFE_LOCAL",
                path_nodes=[start_node],
                waypoints=[[loc_coords[1], loc_coords[0]]],
                segments=[],
                alternative_route_available=False,
                alternative_summary=None,
                hazard_warnings=["Origin is in the immediate vicinity of the designated shelter."],
                closed_roads_encountered=[],
                emergency_guidance="Proceed on foot or light vehicle along municipal terrace access.",
                disclaimer="Decision-support candidate route. Follow District Emergency Operations instructions."
            )

        # 2. Check path existence in current graph (Dijkstra)
        try:
            if start_node not in self.graph or dest_node not in self.graph or not nx.has_path(self.graph, start_node, dest_node):
                # Path severed! Pick the nearest reachable alternate designated shelter
                alternate_target = None
                best_alt_cost = float("inf")
                for candidate_id, c_node in shelter_to_node_map.items():
                    if c_node != dest_node and c_node in self.graph and start_node in self.graph:
                        if nx.has_path(self.graph, start_node, c_node):
                            cost = nx.dijkstra_path_length(self.graph, start_node, c_node, weight="weight")
                            if cost < best_alt_cost:
                                best_alt_cost = cost
                                alternate_target = (candidate_id, c_node)

                if alternate_target:
                    # Switch to alternate viable shelter
                    dest_shelter_id, dest_node = alternate_target
                    shelter_obj = self._find_shelter_for_node(start_node, dest_shelter_id)
                    shelter_props = shelter_obj.get("properties", {})
                    dest_shelter_name = shelter_props.get("name", "Alternate Designated Safe Haven")
                    shelter_capacity = shelter_props.get("capacity", 500)
                    shelter_elev = float(shelter_props.get("elevation_m", 1200))
                else:
                    return self._build_no_route_response(
                        origin_name,
                        "All candidate arterial and bypass corridors to designated safe havens are obstructed by verified landslides or severe flood inundation.",
                        list(self.closed_edges)
                    )

            # Dynamic weight function scaling static road hazard penalties with live Open-Meteo risk
            def dynamic_edge_weight(u: str, v: str, edge_attrs: Dict[str, Any]) -> float:
                eid = edge_attrs.get("edge_id")
                prop = self.road_properties.get(eid, {})
                base_time = float(prop.get("travel_time_mins", edge_attrs.get("travel_time", 20.0)))
                fp = float(prop.get("flood_hazard_penalty", 0.0)) * (1.0 + max(0.0, live_flood_prob))
                lp = float(prop.get("landslide_hazard_penalty", 0.0)) * (1.0 + max(0.0, live_landslide_prob))
                return base_time * (1.0 + 2.0 * fp + 2.5 * lp)

            # Calculate Dijkstra shortest path on live-risk-weighted graph
            path_nodes = nx.dijkstra_path(self.graph, start_node, dest_node, weight=dynamic_edge_weight)
            
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return self._build_no_route_response(
                origin_name,
                "No navigable network path exists between origin and designated havens.",
                list(self.closed_edges)
            )

        # 3. Assemble segments and waypoints
        segments: List[RouteSegment] = []
        waypoints: List[List[float]] = []
        total_dist = 0.0
        total_time = 0.0
        max_flood_pen = 0.0
        max_slide_pen = 0.0

        for i in range(len(path_nodes) - 1):
            u = path_nodes[i]
            v = path_nodes[i+1]
            edge_data = self.graph.get_edge_data(u, v)
            edge_id = edge_data.get("edge_id")
            prop = self.road_properties.get(edge_id, {})
            
            d = prop.get("distance_km", 10.0)
            t = prop.get("travel_time_mins", 20.0)
            fp = prop.get("flood_hazard_penalty", 0.0)
            lp = prop.get("landslide_hazard_penalty", 0.0)
            
            total_dist += d
            total_time += t
            max_flood_pen = max(max_flood_pen, fp)
            max_slide_pen = max(max_slide_pen, lp)
            
            raw_coords = prop.get("coordinates", [])
            ordered_coords = list(reversed(raw_coords)) if u == prop.get("to_node") else raw_coords
            # In GeoJSON coordinates are [lon, lat], for Leaflet waypoints we want [lat, lon]
            for c in ordered_coords:
                if len(c) >= 2:
                    waypoints.append([c[1], c[0]])

            segments.append(RouteSegment(
                edge_id=edge_id,
                from_node=u,
                to_node=v,
                road_name=prop.get("name", "Highway Link"),
                distance_km=d,
                travel_time_mins=t,
                flood_hazard_penalty=fp,
                landslide_hazard_penalty=lp,
                is_closed=False,
                closure_reason=None,
                coordinates=ordered_coords
            ))

        # Check if alternative route exists by computing shortest path with current path edges penalized
        alt_available = False
        alt_summary = None
        try:
            # Create temporary graph with heavy penalty on used path edges to find disjoint alternative
            alt_graph = self.graph.copy()
            for seg in segments:
                if alt_graph.has_edge(seg.from_node, seg.to_node):
                    alt_graph[seg.from_node][seg.from_node if False else seg.to_node]["weight"] *= 5.0
            
            if nx.has_path(alt_graph, start_node, dest_node):
                alt_path = nx.dijkstra_path(alt_graph, start_node, dest_node, weight="weight")
                if alt_path != path_nodes:
                    alt_available = True
                    alt_dist = sum(self.graph[alt_path[j]][alt_path[j+1]]["distance"] for j in range(len(alt_path)-1))
                    alt_time = sum(self.graph[alt_path[j]][alt_path[j+1]]["travel_time"] for j in range(len(alt_path)-1))
                    alt_summary = {
                        "path": alt_path,
                        "distance_km": round(alt_dist, 1),
                        "travel_time_mins": round(alt_time, 1),
                        "description": "Secondary mountain ridge corridor (bypasses main river valley)"
                    }
        except Exception:
            alt_available = False

        # Safety rating
        if max_flood_pen > 0.4 or max_slide_pen > 0.4:
            safety_rating = "CAUTION: MODERATE_HAZARD_EXPOSURE"
        else:
            safety_rating = "LOWER_RISK_CANDIDATE_ROUTE"

        hazard_warnings = [
            f"Live Open-Meteo risk weighting applied (Flood: {live_flood_prob:.0%}, Landslide: {live_landslide_prob:.0%})."
        ]
        if max_flood_pen > 0.3:
            hazard_warnings.append("Route intersects low-lying river canyon segments with elevated flash flood surge potential.")
        if max_slide_pen > 0.35:
            hazard_warnings.append("Route traverses active steep-slope talus screes susceptible to debris flows.")
        if self.closed_edges:
            closed_names = [self.road_properties.get(e, {}).get("name", e) for e in self.closed_edges]
            hazard_warnings.append(f"Route dynamically diverted around {len(self.closed_edges)} closed road(s): {', '.join(closed_names[:2])}.")

        guidance = (
            "RECOMMENDED LOWER-RISK EVACUATION CORRIDOR: Proceed in convoy with headlights on. "
            "Maintain radio communication on SDRF VHF Channel 158.425 MHz. "
            "Yield immediately if spotting rolling debris or sudden river turbidity changes."
        )

        return EvacuationRouteResponse(
            route_id=f"route_{start_node}_{dest_node}",
            status="ROUTE_FOUND",
            origin_name=origin_name,
            destination_name=dest_shelter_name,
            destination_shelter_id=dest_shelter_id,
            shelter_capacity=shelter_capacity,
            shelter_elevation_m=shelter_elev,
            total_distance_km=round(total_dist, 1),
            estimated_travel_time_mins=round(total_time, 1),
            overall_safety_rating=safety_rating,
            path_nodes=path_nodes,
            waypoints=waypoints,
            segments=segments,
            alternative_route_available=alt_available,
            alternative_summary=alt_summary,
            hazard_warnings=hazard_warnings,
            closed_roads_encountered=[
                self.road_properties.get(e, {}).get("name", e) for e in self.closed_edges
            ],
            emergency_guidance=guidance,
            disclaimer="DECISION SUPPORT ROUTE ONLY: Subject to ground verification by Border Roads Organisation (BRO) and SDRF."
        )

    def _build_no_route_response(self, origin: str, reason: str, closed_roads: List[str]) -> EvacuationRouteResponse:
        guidance = (
            "CRITICAL EMERGENCY DIRECTIVE — NO SAFE ROUTE AVAILABLE:\n"
            "All outbound arterial and valley roads are impassable or compromised.\n"
            "1. INITIATE VERTICAL EVACUATION: Immediately move upwards to reinforced multi-story concrete structures or stable bedrock ridges at least 30 meters above the nearest stream channel.\n"
            "2. DO NOT attempt to cross running water, culverts, or fresh landslide scarps.\n"
            "3. Switch VHF radio to Emergency Disaster Mesh: 158.425 MHz (Uttarakhand SDRF/NDRF Tactical Net).\n"
            "4. Await helicopter staging or ground rescue team instructions."
        )
        return EvacuationRouteResponse(
            route_id="no_safe_route",
            status="NO_SAFE_ROUTE",
            origin_name=origin,
            destination_name="NO REACHABLE SHELTER",
            destination_shelter_id="NONE",
            shelter_capacity=0,
            shelter_elevation_m=0.0,
            total_distance_km=0.0,
            estimated_travel_time_mins=0.0,
            overall_safety_rating="CRITICAL: ACCESS_SEVERED",
            path_nodes=[],
            waypoints=[],
            segments=[],
            alternative_route_available=False,
            alternative_summary=None,
            hazard_warnings=[
                "Confirmed arterial and bypass corridors are impassable due to landslides or flood waters.",
                reason
            ],
            closed_roads_encountered=[
                self.road_properties.get(e, {}).get("name", e) for e in closed_roads
            ],
            emergency_guidance=guidance,
            disclaimer="OFFICIAL PROTOCOL: This model recommendation indicates total road severance. Follow vertical refuge instructions."
        )

routing_service = RoutingService()
