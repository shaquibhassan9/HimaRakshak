# HimaRakshak: Smart India Hackathon Presentation & Demonstration Script

> **Speaker Instructions:** Use this script during your 5-to-10 minute presentation to judges. Have the dashboard open on `http://localhost:5173/` and backend running on `http://localhost:8000/`.

---

## 1. Opening Pitch (1 Minute)

> "Respected Judges, welcome to Project **HimaRakshak** — our AI-Powered Multi-Hazard Early Warning and Dynamic Evacuation System designed specifically for India's hilly terrains.
>
> In mountainous states like Uttarakhand, during the monsoon, cloudbursts and landslides do not strike in isolation: they hit simultaneously. When flash floods rush down narrow river gorges and slope failures block highways like NH-07, traditional static maps fail because the designated escape routes become death traps.
>
> HimaRakshak solves this by uniting real-time hydro-meteorological forecasting with dual XGBoost machine learning models, SHAP explainability, and a dynamic graph-theoretic evacuation router that recalculates safe paths the second a road is severed."

---

## 2. Walkthrough of Scenarios (5–6 Minutes)

### Scenario A: Normal Baseline Conditions
1. **Show the Top Navbar & Status:**
   - *"Notice in the top bar: the system is monitoring the Alaknanda and Mandakini valleys in Chamoli. Our operational status is currently **NORMAL**."*
2. **Review Telemetry Cards:**
   - Flash-Flood Risk is evaluated by our trained model at **~8% (Low)**.
   - Landslide Trigger Risk is at **~5% (Low)**.
   - 6-hour rainfall accumulation is **24.8 mm**.
   - Note the transparent **[DEMO]** badge indicating our calibrated baseline.
3. **Show the GIS Map:**
   - *"On our interactive Leaflet map, you can see real settlements (Joshimath, Chamoli, Karnaprayag), designated high-ground safe havens with verified capacities, and navigable road links."*
4. **Demonstrate Route Calculation:**
   - Click **Evacuation Planner** in the top navigation.
   - Select Origin: **Chamoli - Gopeshwar** and Destination: **Government Inter College (Karnaprayag)**.
   - Click **Calculate Safe Route**.
   - Point to the map: *"Dijkstra's algorithm selects the direct NH-07 canyon corridor through Nandaprayag — 31.3 km, taking approximately 52 minutes."*

---

### Scenario B: Severe Cloudburst Simulation
1. **Trigger the Simulation:**
   - In the top navigation bar, click the **Simulate Cloudburst** button.
2. **Explain What Happened on the Backend:**
   - *"When I click this button, the application doesn't just change a visual label. It actually updates our backend meteorological telemetry to simulate a 68 mm/hour cloudburst and a +2.8m river surge."*
3. **Show the Dashboard Changes:**
   - The operational level immediately shifts to **CRITICAL**.
   - Flash-Flood model probability jumps to **>85% (Critical)**.
   - Look at the **SHAP Contributing Factors Chart**: point out that `rainfall_6h_mm` (+1.39) and `river_level_change` (+0.62) are the primary mathematical drivers identified by our TreeExplainer.
4. **Inspect the Draft Advisory:**
   - Scroll to the **Disaster Advisories Panel**: an automated draft alert (`ALT-2026-DRAFT-...`) has been generated.
   - Click **Approve Draft**, then **Publish Alert**.
   - Click **View CAP** to show the judges the official Common Alerting Protocol XML schema.

---

### Scenario C: Dynamic Road Closure & Detour Recalculation
1. **Simulate a Road Closure:**
   - Go to the **Evacuation Planner** page.
   - Click the button **Simulate Road Closure**.
2. **Observe the Dynamic Detour:**
   - Notice the NH-07 Chamoli–Nandaprayag canyon segment is now marked with a pulsing red roadblock.
   - Point to the green route: *"The system immediately excludes the severed canyon road and recalculates the path using NetworkX. Instead of directing evacuees into the landslide zone, it routes them over the higher-elevation **MDR-27 Pokhari ridge bypass** (36.4 km, ~55 mins)!"*
   - Point out the yellow notice banner: *"Dynamic Detour in Effect — Rerouted via higher-elevation ridge bypass."*

---

### Scenario D: The "NO SAFE ROUTE" Emergency Protocol
1. **Show Total Severance:**
   - *"Now, what happens if both the canyon road and the ridge bypass are completely blocked?"*
   - Point to the test case: when all outward exits are impassable, HimaRakshak triggers the **NO SAFE ROUTE AVAILABLE** crimson override banner.
2. **Explain Vertical Evacuation Guidance:**
   - *"Rather than giving false hope or sending people into flooded roads, HimaRakshak issues official vertical evacuation directives: ascend immediately to reinforced concrete structures or bedrock ridges at least 30m above river level, and switch radios to the SDRF VHF Emergency Net on 158.425 MHz."*

---

### Scenario E: Reset Back to Normal
1. Click **Reset** in the top navigation bar.
2. Point out that all closed roads reopen, rainfall returns to normal baseline, and all dashboard meters return to **NORMAL**.

---

## 3. Technical Explanation for Judges' Q&A

### Q1: "Why did you use XGBoost instead of Deep Learning (LSTM/CNN)?"
> **Answer:**
> *"Himalayan disaster events are tabular hydro-meteorological and geotechnical features (slope angle, 7-day antecedent rainfall, river stage surge rates). XGBoost is the gold standard for structured tabular data, trains fast, handles class imbalance gracefully (`scale_pos_weight`), and allows native, exact feature attribution via SHAP TreeExplainer. Deep learning models like LSTMs require continuous high-frequency sensor streams that are rarely available in remote mountain valleys."*

### Q2: "How does your routing algorithm account for hazard risk?"
> **Answer:**
> *"We do not just calculate the shortest distance. We use Dijkstra's algorithm with a custom impedance cost function on the NetworkX graph:*
> $$\text{Impedance} = \text{TravelTime} \times (1 + 2.0 \cdot \text{FloodHazard} + 2.5 \cdot \text{LandslideHazard})$$
> *This mathematically penalizes roads running near active flood lines or steep debris talus, ensuring evacuees take safer corridors even if they are slightly longer."*

### Q3: "What happens if there is no internet in the disaster zone?"
> **Answer:**
> *"HimaRakshak is designed with an offline-first architecture. All GeoJSON road geometries, designated shelter coordinates, and pre-trained XGBoost weights are cached locally on the edge server. Even without internet or cloud APIs, local authorities can run the entire system on a field laptop or local Wi-Fi mesh router."*
