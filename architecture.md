# HimaRakshak Architecture & Technical Specification

## 1. System Overview

HimaRakshak is structured into an asynchronous RESTful backend built with FastAPI and an interactive, data-dense command center built with React 19 and Vite.

```mermaid
flowchart TD
    subgraph Data Layer
        GW[Google Weather API / Demo Archive]
        GEO[GeoJSON Corridors & Shelters]
        HIST[Synthetic Himalayan Hydro-Geotechnical Baseline]
    end

    subgraph Backend Core
        WS[Weather Service]
        FS[Flood Prediction Model XGBoost]
        LS[Landslide Prediction Model XGBoost]
        SHAP[SHAP TreeExplainer]
        RE[Multi-Hazard Operational Risk Engine]
        ROUTER[NetworkX Dijkstra Evacuation Router]
        ALERTS[Alert Management Service CAP 1.2]
    end

    subgraph Frontend Client
        DASH[Command Center Dashboard]
        MAP[Leaflet GIS Hazard Workspace]
        EVAC[Evacuation Planner & Route Recalculator]
        ALERT_DESK[CAP Emergency Advisories Desk]
    end

    GW --> WS
    HIST --> FS
    HIST --> LS
    WS --> RE
    FS --> SHAP
    LS --> SHAP
    FS --> RE
    LS --> RE
    GEO --> ROUTER
    RE --> ALERTS
    RE --> DASH
    ROUTER --> EVAC
    GEO --> MAP
    ALERTS --> ALERT_DESK
```

---

## 2. Multi-Hazard Operational Risk Engine

The Multi-Hazard Risk Engine (`risk_service.py`) combines independent flood and landslide probabilities with active road closures and hydrological surge rates.

### Operational Level Determination Matrix:

| Operational Level | Condition Triggers | System Action |
| :--- | :--- | :--- |
| **NORMAL** | Flood Prob < 0.25 AND Landslide Prob < 0.25 AND No Road Closures | Routine monitoring, telemetry stable |
| **WATCH** | Flood Prob 0.25–0.50 OR Landslide Prob 0.25–0.50 | Enhanced monitoring, test communications |
| **WARNING** | Flood Prob 0.50–0.75 OR Landslide Prob 0.50–0.75 OR (Moderate + Road Closure) | Advisory drafted, stage excavators at choke points |
| **CRITICAL** | Flood Prob > 0.75 OR Landslide Prob > 0.75 OR Both High OR Active Road Closures in Flood Zone | Immediate alert published, recommend haven evacuation, activate SDRF Net |

---

## 3. Evacuation Routing & Graph Impedance Model

The road network in the Chamoli/Alaknanda corridor is modeled as an undirected weighted graph $G = (V, E)$ using NetworkX.

### 1. Vertices ($V$)
Nodes represent key settlements and highway intersections:
- `vil_joshimath` (Elev: 1890m)
- `vil_helang` (Elev: 1520m)
- `vil_pipalkoti` (Elev: 1260m)
- `vil_chamoli` (Elev: 1450m)
- `vil_nandaprayag` (Elev: 870m)
- `vil_karnaprayag` (Elev: 780m)
- `vil_gauchar` (Elev: 800m)
- `vil_rudraprayag` (Elev: 610m)
- `vil_tilwara` (Elev: 720m)
- `vil_guptkashi` (Elev: 1319m)

### 2. Edges ($E$) and Impedance Cost Formula
Each edge $e = (u, v)$ has a base travel time $T_e$ (minutes) and multi-hazard risk penalties:
$$\text{Weight}(e) = T_e \times \left(1.0 + 2.0 \cdot P_{\text{flood}}(e) + 2.5 \cdot P_{\text{landslide}}(e)\right)$$

Where:
- $P_{\text{flood}}(e) \in [0.0, 1.0]$: Inundation susceptibility of the road segment based on river gorge proximity.
- $P_{\text{landslide}}(e) \in [0.0, 1.0]$: Slope instability penalty derived from metamorphic slope angle and talus history.

### 3. Dynamic Choke Point Exclusion
If an edge $e$ is flagged with `is_closed = True`:
$$e \notin E(G)$$
The edge is removed from the active graph. Dijkstra's algorithm computes the shortest path on the remaining subgraph. If all outward edges from a node are removed, the algorithm returns status `NO_SAFE_ROUTE`.

---

## 4. Explainable AI (SHAP) Integration

For both Flash-Flood and Landslide models, HimaRakshak uses `shap.TreeExplainer` on the trained XGBoost decision trees.
For each prediction request $x$:
$$\phi_i(x) = \text{SHAP value for feature } i$$
- $\phi_i > 0$: Feature pushed the prediction towards disaster occurrence.
- $\phi_i < 0$: Feature suppressed disaster occurrence.

The top contributing features are extracted, mapped to human-readable descriptors (e.g., `rainfall_6h_mm` $\rightarrow$ "Sustained 6-hour monsoon precipitation"), and rendered as interactive bars on the frontend dashboard.

---

## 5. Security & Privacy Guarantees

1. **API Keys Stored in Backend Only:** The Google Maps Platform Weather API key (`GOOGLE_WEATHER_API_KEY`) is stored in `.env` and read exclusively by the backend service. It is never bundled into React code.
2. **Transparent Demonstration Labeling:** When live data are unavailable, every card, map overlay, and alert draft displays visible metadata tags (`data_mode: "demo"`).
3. **No Synthetic Claims of Real Hazards:** All mock geometries and sample settlements are clearly documented as demonstration envelopes.
