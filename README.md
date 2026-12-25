# HimaRakshak: AI-Powered Multi-Hazard Early Warning & Dynamic Evacuation System

[![Smart India Hackathon](https://img.shields.io/badge/SIH-2026%20Prototype-cyan.svg)](https://www.sih.gov.in/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%200.110+-009688.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React%2019%20%2B%20Vite-61DAFB.svg)](https://vitejs.dev/)
[![XGBoost](https://img.shields.io/badge/ML-XGBoost%20%2B%20SHAP-orange.svg)](https://xgboost.readthedocs.io/)
[![NetworkX](https://img.shields.io/badge/Routing-NetworkX%20Dijkstra-blue.svg)](https://networkx.org/)

> **Prototype Recommendation Notice:** HimaRakshak is an automated decision-support system designed for India's flood- and landslide-prone hilly regions. In real-world emergencies, ground instructions and statutory evacuation orders issued by the National Disaster Management Authority (NDMA), Uttarakhand State Disaster Management Authority (USDMA), and District Magistrates take precedence.

---

## 1. Project Overview & Problem Statement

India's Himalayan river basins (such as the Alaknanda and Mandakini valleys in Uttarakhand) face catastrophic multi-hazard risks during the monsoon:
1. **Intense Cloudbursts & Flash Floods:** Sudden catchment downpours cause rapid river stage surges (+1m to +3m per hour) along narrow gorges.
2. **Rainfall-Triggered Landslides & Debris Flows:** Saturated regolith and steep metamorphic slopes (>30°) cause slope failure, cutting off single-artery national highways (e.g., NH-07 to Badrinath and NH-107 to Kedarnath).
3. **Compound Roadway Isolation:** When valley highways are submerged or blocked by debris, communities become isolated. Without dynamic routing, evacuees and emergency vehicles risk heading into blocked or submerged choke points.

**HimaRakshak** solves this problem by uniting:
- **Dual Machine Learning Hazard Prediction:** XGBoost classifiers predicting flash-flood occurrence and short-term landslide triggers with SHAP feature explainability.
- **Dynamic Multi-Hazard Routing Engine:** NetworkX graph-based Dijkstra router that weights road hazards and dynamically recalculates routes when roads are severed by rockfalls or flood waters.
- **Critical "NO SAFE ROUTE" Protocol:** Directs vertical evacuation when all valley exits are blocked.
- **Common Alerting Protocol (CAP 1.2) Management Desk:** Structured drafting, verification, and broadcast workflows.

---

## 2. System Architecture

```
                       +---------------------------------------+
                       |   Google Maps Platform Weather API    |
                       |       (or Calibrated Demo Mode)       |
                       +-------------------+-------------------+
                                           |
                                           v
+---------------------------------------------------------------------------------+
|                               FASTAPI BACKEND                                   |
|                                                                                 |
|  +------------------------+   +------------------------+   +-----------------+  |
|  |  Flash-Flood Model     |   |  Landslide Model       |   |  GIS Service    |  |
|  |  (XGBoost Classifier)  |   |  (XGBoost Classifier)  |   |  (GeoJSON)      |  |
|  +-----------+------------+   +-----------+------------+   +--------+--------+  |
|              |                            |                         |           |
|              +--------------------+-------+                         |           |
|                                   |                                 |           |
|                                   v                                 |           |
|                     +---------------------------+                   |           |
|                     | Multi-Hazard Risk Engine  |<------------------+           |
|                     +-------------+-------------+                   |           |
|                                   |                                 |           |
|                                   v                                 v           |
|                     +---------------------------+   +------------------------+  |
|                     | Alert Management Service  |   | NetworkX Router        |  |
|                     | (CAP 1.2 Drafting)        |   | (Dijkstra Pathfinding) |  |
|                     +---------------------------+   +------------------------+  |
+-----------------------------------+---------------------------------------------+
                                    | REST API (/api)
                                    v
+---------------------------------------------------------------------------------+
|                              REACT + VITE FRONTEND                              |
|  - Real-Time Command Center Dashboard (Telemetry Metrics, SHAP Impact Dials)   |
|  - Interactive Leaflet GIS Workspace (Basemaps, Inundation Zones, Choke Points) |
|  - Dynamic Evacuation Planner (Dijkstra Routes, Detour Banners, Vertical Safe)  |
|  - CAP 1.2 Disaster Advisories Desk (Draft -> Approved -> Published)            |
+---------------------------------------------------------------------------------+
```

---

## 3. Technology Stack

- **Frontend:** React 19, Vite, Tailwind CSS, Leaflet, Recharts, Lucide React.
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, Uvicorn, Requests, HTTPX.
- **Machine Learning & Explainability:** XGBoost v3.4, Scikit-learn, Pandas, NumPy, Joblib, SHAP (TreeExplainer).
- **GIS & Network Routing:** NetworkX, GeoJSON, Shapely.
- **Weather Integration:** Google Maps Platform Weather API with fallback to local demonstration time-series archive.

---

## 4. Folder Structure

```
himarakshak/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI entrypoint & CORS middleware
│   │   ├── config.py                   # Environment & study area settings
│   │   ├── schemas.py                  # Pydantic v2 request/response schemas
│   │   ├── api/
│   │   │   ├── health.py               # GET /api/health
│   │   │   ├── weather.py              # GET /api/weather/current & /forecast
│   │   │   ├── predictions.py          # POST /api/predict/flood & /landslide
│   │   │   ├── hazards.py              # POST /api/hazards/assess, GET /map, GET /exposure
│   │   │   ├── evacuation.py           # POST /api/evacuation/route, /simulate-closure
│   │   │   ├── alerts.py               # GET /api/alerts, POST /preview, PATCH /{id}
│   │   │   └── demo.py                 # POST /api/demo/heavy-rainfall, /reset
│   │   ├── services/
│   │   │   ├── weather_service.py      # Google Weather API & demo archive
│   │   │   ├── flood_service.py        # Flash-flood prediction service
│   │   │   ├── landslide_service.py    # Landslide trigger prediction service
│   │   │   ├── risk_service.py         # Multi-hazard operational risk engine
│   │   │   ├── gis_service.py          # GeoJSON loader & exposure assessment
│   │   │   ├── routing_service.py      # NetworkX Dijkstra routing engine
│   │   │   └── alert_service.py        # CAP alert lifecycle management
│   │   ├── models/
│   │   │   ├── flood_model.py          # XGBoost + SHAP wrapper for floods
│   │   │   └── landslide_model.py      # XGBoost + SHAP wrapper for landslides
│   │   └── data/
│   │       ├── sample_locations.geojson # Chamoli settlements & populations
│   │       ├── sample_shelters.geojson  # High-ground designated safe havens
│   │       ├── sample_roads.geojson     # Highway network & mountain bypasses
│   │       ├── sample_weather.csv       # Baseline 24-hour meteorological series
│   │       ├── trained_flood_model.joblib
│   │       ├── trained_landslide_model.joblib
│   │       └── model_metadata.json      # Verification metrics & ROC-AUC scores
│   ├── training/
│   │   ├── train_flood_model.py         # Flood model training & evaluation
│   │   ├── train_landslide_model.py     # Landslide model training & evaluation
│   │   └── evaluate_models.py           # Verification & SHAP test suite
│   ├── tests/
│   │   ├── test_health.py               # Health check verification
│   │   ├── test_predictions.py          # ML prediction & category verification
│   │   ├── test_routing.py              # Routing, closures, detour, NO SAFE ROUTE
│   │   └── test_alerts.py               # Alert drafting, review, simulation reset
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.tsx              # Persistent 9-module operations navigation
│   │   │   ├── TopNav.tsx               # Top header with connectivity, mode badge, and triggers
│   │   │   ├── MetricCard.tsx           # Telemetry metrics with data mode badges
│   │   │   ├── RiskBadge.tsx            # NORMAL, WATCH, WARNING, CRITICAL tokens
│   │   │   ├── HazardMap.tsx            # Leaflet GIS map with multi-layer overlays
│   │   │   ├── RiskChart.tsx            # Rainfall timeline & SHAP factor charts
│   │   │   ├── AlertPanel.tsx           # Recent advisories with CAP preview modal
│   │   │   └── RoutePanel.tsx           # Dijkstra router with detour recalculation
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx            # 1. Overview Command Center Dashboard
│   │   │   ├── HazardMapPage.tsx        # 2. Live GIS Map Workspace
│   │   │   ├── FloodAssessmentPage.tsx  # 3. Flash-Flood Predictive Assessment
│   │   │   ├── LandslideAssessmentPage.tsx # 4. Landslide Susceptibility & Trigger Assessment
│   │   │   ├── EvacuationPage.tsx       # 5. Evacuation Planner & Detour Router
│   │   │   ├── AlertsPage.tsx           # 6. Alerts Centre & CAP 1.2 Advisories Desk
│   │   │   ├── CommunityExposurePage.tsx # 7. Community Exposure & Lifeline Matrix
│   │   │   ├── DataModelsPage.tsx       # 8. Data Sources, Pipeline & Model Metrics
│   │   │   └── SettingsPage.tsx         # 9. Corridor Configuration & Thresholds
│   │   ├── services/
│   │   │   └── api.ts                   # Centralized REST client
│   │   ├── App.tsx                      # Root application layout & state
│   │   ├── main.tsx
│   │   └── index.css                    # Tailwind CSS + Leaflet dark theme
│   ├── index.html
│   ├── vite.config.ts
│   └── package.json
│
├── docs/
│   ├── architecture.md                  # Comprehensive technical design & data flow
│   ├── data_sources.md                  # Telemetry feeds, GPM IMERG, Copernicus DEM
│   ├── model_evaluation.md              # ML metrics, confusion matrices, ROC-AUC, SHAP
│   ├── evacuation_routing.md            # NetworkX graph formulas, impedance, and detours
│   └── limitations.md                   # Operational constraints & deployment needs
│
├── demo_script.md                       # Step-by-step judge presentation script
├── docker-compose.yml                   # Containerized deployment spec
└── .gitignore
```

---

## 5. Installation & Setup Instructions

### Prerequisites
- Python 3.10+ (Tested on Python 3.14.6)
- Node.js 18+ (Tested on Node v26.5.0, npm 11.17.0)

### Step 1: Backend Setup
```bash
# Navigate to the backend directory
cd backend

# (Optional) Create and activate a virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Environment Variables
Create a `.env` file in `backend/` (or copy `.env.example`):
```bash
cp .env.example .env
```
Contents:
```ini
GOOGLE_WEATHER_API_KEY=your_key_here  # Optional: leave blank for demonstration mode
APP_MODE=demo                         # "demo" or "live"
HOST=0.0.0.0
PORT=8000
```
> **Note:** If `GOOGLE_WEATHER_API_KEY` is not provided, HimaRakshak automatically and transparently operates in **Demonstration Mode** using calibrated time-series archives.

### Step 3: Run Machine Learning Training (Optional - Models Pre-trained)
To retrain and evaluate the models:
```bash
python training/train_flood_model.py
python training/train_landslide_model.py
python training/evaluate_models.py
```

### Step 4: Run Automated Tests
```bash
python -m pytest -v tests/
```
All 10 unit and integration tests will execute and pass.

### Step 5: Start the Backend Server
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
The FastAPI Swagger UI is available at: `http://localhost:8000/docs`

---

## 6. Frontend Setup & Startup

```bash
# Navigate to the frontend directory
cd ../frontend

# Install dependencies (already linked in development)
npm install

# Start Vite development server
npm run dev
```

Open `http://localhost:5173/` in your browser.

---

## 7. Interactive Judge Demonstration Scenarios

HimaRakshak includes 4 end-to-end operational scenarios designed for hackathon evaluation:

1. **Scenario A: Normal Baseline Conditions**
   - Click **Reset** in the top navigation.
   - Observe baseline telemetry: Flash-Flood probability ~8%, Landslide probability ~5%, Status: **NORMAL**.
   - Navigate to **Evacuation Planner**: calculate route from *Chamoli* to *Karnaprayag*. The router selects the direct NH-07 canyon corridor (31.3 km, ~52 mins).

2. **Scenario B: Severe Cloudburst Simulation**
   - Click **Simulate Cloudburst** in the top navigation bar.
   - The backend sets high rainfall intensity (68 mm/h, 155 mm/6h) and a +2.8m river stage surge.
   - The status updates to **CRITICAL**.
   - The **SHAP factor importance chart** highlights `rainfall_6h_mm` (+1.393) and `river_level_surge` as primary risk drivers.
   - A draft emergency alert is automatically generated on the **Alerts Desk**.

3. **Scenario C: Dynamic Road Closure & Detour Recalculation**
   - Click **Simulate Closure** (or in the Evacuation page, click *Simulate Road Closure*).
   - NH-07 along the Chamoli-Nandaprayag canyon is severed by a simulated rockfall.
   - The router recalculates and automatically identifies the **MDR-27 Pokhari ridge bypass** (36.4 km, ~55 mins) avoiding the blocked canyon!
   - A prominent **Dynamic Detour Banner** appears explaining why the direct route was diverted.

4. **Scenario D: NO SAFE ROUTE Protocol Trigger**
   - If outward exits are severed, observe the crimson **NO SAFE ROUTE AVAILABLE** banner.
   - The system triggers vertical evacuation instructions: climb to stable bedrock terraces at least 30m above river level and tune VHF radios to the SDRF Disaster Net (158.425 MHz).

---

## 8. License & Acknowledgements
- Developed for **Smart India Hackathon (SIH 2026)**.
- Data structures and study geography based on the Alaknanda and Mandakini valleys, Chamoli District, Uttarakhand.

---

## 9. Project Documentation

- [Software Requirements Specification — 20-Page SRS (DOCX)](docs/HimaRakshak_SRS.docx)
- [Project Presentation — 10-Slide Deck (PPTX)](docs/HimaRakshak_Presentation.pptx)
- Live Web Dashboard: `https://himarakshak-web.onrender.com`
- FastAPI Swagger Docs: `https://himarakshak-api.onrender.com/docs`
