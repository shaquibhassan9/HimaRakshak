# HimaRakshak Data Sources & Remote Sensing Feeds

This document details the environmental feeds, spatial datasets, satellite observations, and demographic records utilized in the HimaRakshak Early Warning System.

---

## 1. Summary of Data Feeds

| Data Source | Type | Spatial / Temporal Resolution | Access Method | Operational Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Google Maps Weather API** | Real-time weather observation & forecast | Station/Point lookup, updated half-hourly | REST HTTPS API (`GOOGLE_WEATHER_API_KEY`) | Current precipitation rate, temperature, humidity, wind vector, 6h forecast |
| **Demonstration Weather Archive** | Calibrated monsoon observation archive | Point-based hourly records | Local CSV (`sample_weather.csv`) | Safe offline fallback for hackathon demonstration when API key is unset |
| **NASA GPM IMERG** | Satellite precipitation estimates | 0.1° $\times$ 0.1° (~10km), 30-min cadence | NASA Earthdata HTTPS / OPeNDAP | Catchment-wide precipitation accumulations (1h, 3h, 6h, 24h) |
| **Copernicus GLO-30 DEM** | Digital Elevation Model | 30-meter grid resolution | Copernicus Open Access Hub / Local GeoTIFF | Slope gradient (°), planar curvature, valley terrace elevations |
| **OpenStreetMap (OSM)** | Road network geometry & attributes | Vector line geometry, road class, surface | Overpass API / GeoJSON | Graph topology for NetworkX dynamic evacuation routing (NH-07, MDR-27) |
| **Designated Safe Havens** | Emergency relief shelters | Vector point features with validated capacities | Uttarakhand State Disaster Management Authority (USDMA) | Evacuation destination points with verified capacities and flood-safe elevations |
| **Census of India & DDMP** | Demographic and settlement records | Village level counts | District Disaster Management Plan (DDMP Chamoli) | Community exposure telemetry and vulnerable population counts |

---

## 2. Ingestion Details & Protocols

### A. Google Maps Platform Weather API
- **Endpoint:** `https://weather.googleapis.com/v1/currentConditions:lookup`
- **Request Parameters:**
  - `key`: Passed securely from backend environment (`GOOGLE_WEATHER_API_KEY`)
  - `location.latitude`: Latitude in decimal degrees (default: `30.4124`)
  - `location.longitude`: Longitude in decimal degrees (default: `79.3308`)
- **Normalized Internal Fields:**
  - `temperature_c` (Air temperature in Celsius)
  - `humidity_pct` (Relative humidity percentage)
  - `precipitation_amount_mm` (1-hour precipitation volume)
  - `wind_speed_kmh` (Wind speed in km/h)
  - `condition_text` (Meteorological descriptor)
  - `data_mode`: Set to `"live"` when queried from API; `"demo"` when using fallback.

### B. Terrain Elevation & Morphometry (Copernicus / SRTM DEM)
- **Derived Physical Variables:**
  - **Slope Gradient ($\theta$):** $\theta = \arctan\left(\sqrt{\left(\frac{\partial z}{\partial x}\right)^2 + \left(\frac{\partial z}{\partial y}\right)^2}\right)$
  - **Planar Curvature ($K_p$):** Rate of change of aspect along the contour line, determining flow convergence vs divergence.
  - **Distance to River ($D_{\text{river}}$):** Euclidean distance from mapped Alaknanda/Mandakini river channels.

### C. OpenStreetMap (OSM) Road Network
- High-altitude Himalayan corridors extracted:
  - **NH-07 (Badrinath National Highway):** Primary arterial route connecting Rishikesh $\to$ Devprayag $\to$ Rudraprayag $\to$ Karnaprayag $\to$ Nandaprayag $\to$ Chamoli $\to$ Pipalkoti $\to$ Helang $\to$ Joshimath.
  - **MDR-27 (Pokhari Ridge Road):** Secondary bypass corridor traversing higher ridge terrain, providing critical redundancy when NH-07 river-level gorges are blocked by rockfalls or flood surges.

---

## 3. Data Integrity & Safety Guarantees

1. **No Fabricated Live Values:** If the Google Weather API key is absent or an API request fails, HimaRakshak explicitly flags the feed as `DEMO MODE (CALIBRATED)`. It never presents synthetic data as live data.
2. **No Invented Shelters:** Only official schools, polytechnics, and GMVN tourist bungalows designated as relief shelters by district authorities are included in the routing graph.
3. **Transparent Population Exposure:** Population figures are documented strictly from Census records and district plans. Exposure measures inhabitants residing in the physical hazard zone; it does not project casualties.
