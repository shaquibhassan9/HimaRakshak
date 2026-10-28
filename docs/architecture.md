# HimaRakshak System Architecture & Technical Specification

> **Official Title:** HimaRakshak — AI-Powered Multi-Hazard Early Warning and Dynamic Evacuation System  
> **Tagline:** Predict Danger. Find Safety. Protect Lives.  
> **Scope:** Multi-hazard early warning prototype tailored for India's hilly terrains (Uttarakhand Chamoli corridor baseline).

---

## 1. High-Level System Architecture

HimaRakshak is designed as a modular, decoupled, data-dense emergency operations platform. It adheres to strict separation of concerns across data ingestion, machine-learning inference, graph-based routing, GIS spatial processing, and emergency alert lifecycle management.

```mermaid
flowchart TD
    subgraph Data Ingestion Layer
        GW[Google Weather Platform API / Safe Demo Archive]
        GPM[NASA GPM IMERG Precipitation Telemetry]
        DEM[Copernicus 30m DEM Elevation Grid]
        OSM[OpenStreetMap Highway Vectors]
        SHELTERS[Verified Safe Havens Registry]
    end

    subgraph Backend Core (FastAPI / Python 3.14)
        WS[Weather Service & Normalizer]
        FS[Flood Prediction Model - XGBoost]
        LS[Landslide Prediction Model - XGBoost]
        SHAP[SHAP TreeExplainer Attribution Engine]
        RE[Multi-Hazard Operational Risk Engine]
        ROUTER[NetworkX Dijkstra Dynamic Evacuation Router]
        GIS[GeoPandas / GeoJSON Spatial Exposure Engine]
        ALERTS[Alert Management Service - CAP 1.2 Protocol]
        DEMO[Hackathon Simulation Controller]
    end

    subgraph Frontend Operations Command Center (React 19 / Vite / Tailwind)
        SIDEBAR[Persistent 9-Module Operations Sidebar]
        TOPNAV[Top Navigation Bar - Connectivity & Feed Badge]
        DASH[Command Center Overview Dashboard]
        MAP[Live GIS Multi-Hazard Map Workspace]
        FLOOD_PAGE[Flash-Flood Predictive Assessment Page]
        SLIDE_PAGE[Landslide Susceptibility & Trigger Assessment Page]
        EVAC_PAGE[Dynamic Evacuation & Detour Planner]
        ALERT_PAGE[CAP Emergency Advisories Desk]
        EXP_PAGE[Community Exposure & Infrastructure Matrix]
        MODELS_PAGE[Model Evaluation Metrics & Data Sources Desk]
        SETTINGS_PAGE[Corridor Configuration & Threshold Settings]
    end

    GW --> WS
    GPM --> WS
    WS --> RE
    DEM --> LS
    FS --> SHAP
    LS --> SHAP
    FS --> RE
    LS --> RE
    OSM --> ROUTER
    SHELTERS --> ROUTER
    SHELTERS --> GIS
    RE --> ALERTS
    ROUTER --> EVAC_PAGE
    GIS --> MAP
    GIS --> EXP_PAGE
    RE --> DASH
    ALERTS --> ALERT_PAGE
    FS --> FLOOD_PAGE
    LS --> SLIDE_PAGE
    DEMO --> WS
    DEMO --> ROUTER
```

---

## 2. Component Breakdown

### A. FastAPI Backend Core
- **Framework:** FastAPI with Pydantic v2 schemas and Uvicorn ASGI server.
- **Micro-Services Structure:**
  - `weather_service.py`: Queries Google Weather API if configured (`GOOGLE_WEATHER_API_KEY`), or serves calibrated demonstration archive.
  - `flood_model.py`: XGBoost Classifier (v2.1) trained on 11 hydro-meteorological features with SHAP explainability.
  - `landslide_model.py`: XGBoost Landslide Classifier (v2.1) evaluating slope angle, curvature, antecedent moisture, and dynamic rainfall triggers.
  - `risk_service.py`: Multi-hazard synthesis classifying threat states into `NORMAL`, `WATCH`, `WARNING`, and `CRITICAL`.
  - `routing_service.py`: NetworkX graph modeling roads with hazard impedance penalties and dynamic road-closure detour recalculations.
  - `gis_service.py`: Spatial intersection analysis computing affected settlements, population exposure, and infrastructure risks.
  - `alert_service.py`: OASIS CAP 1.2-compliant alert lifecycle tracking (`DRAFT` $\to$ `PENDING_REVIEW` $\to$ `APPROVED` $\to$ `PUBLISHED` $\to$ `RESOLVED`).

### B. React Frontend Operations Client
- **Persistent Sidebar Navigation:** Clean access across all 9 operational modules (Overview, Live GIS Map, Flood Assessment, Landslide Assessment, Evacuation Planner, Alerts Centre, Community Exposure, Data & Models, Settings).
- **Authoritative Top Navigation Bar:**
  - Connectivity status dots (FastAPI, ML Engine, Weather API).
  - Prominent **LIVE DATA FEED** vs **DEMO MODE (CALIBRATED)** badge.
  - Real-time timestamp with refresh trigger.
  - Sector switcher (Chamoli, Rudraprayag, Uttarkashi).
  - Quick simulation trigger controls (Simulate Cloudburst, Simulate Road Block, Reset All).
  - Notifications drawer displaying active warnings.
- **Design System:** Dark navy theme (`#0B1120`), cards (`#141D2E`), primary accent (`#38BDF8`), success (`#22C55E`), warning (`#F59E0B`), critical (`#EF4444`).

---

## 3. Communication Protocol

All communication occurs over type-safe JSON REST endpoints:
- Base URL configurable via `VITE_API_BASE_URL` (default: `http://localhost:8000/api`).
- Strict HTTP status codes (`200 OK`, `400 Bad Request`, `404 Not Found`, `500 Internal Server Error`).
- Automated OpenAPI/Swagger documentation available live at `/docs`.
