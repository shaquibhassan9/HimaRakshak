# HimaRakshak: Data Sources & Telemetry Reference

## 1. Meteorological Data

### Primary Live Source: Google Maps Platform Weather API
- **Endpoint:** `https://weather.googleapis.com/v1/currentConditions:lookup`
- **Authentication:** `GOOGLE_WEATHER_API_KEY` (configured on backend only)
- **Extracted Observations:**
  - `temperature.degrees`: Current ambient temperature (°C)
  - `relativeHumidity`: Atmospheric moisture percentage (%)
  - `precipitation.probability`: Likelihood of rain (%)
  - `precipitation.amount`: Current rate of rainfall (mm)
  - `wind.speed`: Sustained wind velocity (km/h)
  - `weatherCondition.description`: Textual condition (e.g. "Heavy Rain")

### Secondary / Demonstration Source: Local Time-Series Archive
- **File:** `backend/app/data/sample_weather.csv`
- **Usage:** Automatically activated when `GOOGLE_WEATHER_API_KEY` is omitted or when offline.
- **Fields:** Provides 24-hour time series of cumulative rainfall (`rainfall_1h_mm`, `rainfall_3h_mm`, `rainfall_6h_mm`, `rainfall_24h_mm`).

---

## 2. Spatial & Topographic Datasets (GeoJSON)

### Settlements & Communities (`sample_locations.geojson`)
Covers the Alaknanda and Mandakini river valleys in Chamoli & Rudraprayag districts:
- **Joshimath Upper Town:** Lat 30.5564, Lon 79.5658, Elev 1890m, Pop 16,700
- **Helang Gorge:** Lat 30.5284, Lon 79.5120, Elev 1520m, Pop 1,450
- **Pipalkoti Valley:** Lat 30.4300, Lon 79.4300, Elev 1260m, Pop 3,200
- **Chamoli - Gopeshwar:** Lat 30.4000, Lon 79.3300, Elev 1450m, Pop 21,400
- **Nandaprayag Confluence:** Lat 30.3300, Lon 79.3200, Elev 870m, Pop 1,800
- **Karnaprayag Town:** Lat 30.2600, Lon 79.2200, Elev 780m, Pop 8,300
- **Gauchar Airstrip:** Lat 30.2850, Lon 79.1550, Elev 800m, Pop 7,200
- **Rudraprayag Sangam:** Lat 30.2844, Lon 78.9811, Elev 610m, Pop 9,300
- **Tilwara Mandakini:** Lat 30.3470, Lon 78.9850, Elev 720m, Pop 2,100
- **Guptkashi Ridge:** Lat 30.5229, Lon 79.0768, Elev 1319m, Pop 4,800

### Designated Emergency Safe Havens (`sample_shelters.geojson`)
Verified emergency safe havens situated on stable geological terraces above historical flood lines:
- **District Relief Haven - Gopeshwar Polytechnic:** Elev 1520m (320m above river), Cap 850, Helipad adjacent.
- **State Emergency Relief Hub - Gauchar Sports Stadium:** Elev 820m, Cap 1200, Helipad & multi-axle vehicle access.
- **Government Inter College Upper Terrace Haven (Karnaprayag):** Elev 890m (110m above sangam), Cap 650.
- **GMVN Reinforced Tourist Complex (Pipalkoti):** Elev 1340m, Cap 400, Reinforced concrete superstructure.
- **Ravigram Stable Bedrock Community Haven (Joshimath):** Elev 1960m, Cap 500, Bedrock gneiss foundation.
- **Upper Rudraprayag Sports Stadium Complex:** Elev 720m, Cap 900, Regional SDRF logistics staging point.

### Road Network Topology (`sample_roads.geojson`)
- **NH-07 (Badrinath Highway):** Arterial route along the Alaknanda canyon connecting Joshimath $\leftrightarrow$ Helang $\leftrightarrow$ Pipalkoti $\leftrightarrow$ Chamoli $\leftrightarrow$ Nandaprayag $\leftrightarrow$ Karnaprayag $\leftrightarrow$ Gauchar $\leftrightarrow$ Rudraprayag.
- **MDR-27 (Chamoli-Pokhari-Karnaprayag Mountain Ridge Bypass):** Strategic 36.4km high-altitude bypass that stays 400m above the riverbed, avoiding canyon flood and debris zones.
- **NH-107 (Kedarnath Highway):** Rudraprayag $\leftrightarrow$ Tilwara $\leftrightarrow$ Guptkashi.
