# HimaRakshak: Machine Learning Model Evaluation Report

## 1. Overview & Validation Methodology

Disaster early warning systems must prioritize **high recall** (minimizing false negatives/missed disaster events) while maintaining acceptable precision to prevent "warning fatigue".

HimaRakshak incorporates two separate XGBoost classifiers trained with physical constraints derived from Himalayan hydrology and geotechnical slope mechanics:
1. **Flash-Flood Prediction Model:** Predicts probability of rapid valley floor submergence and gorge inundation within a 6-hour forecast window.
2. **Landslide Trigger Model:** Predicts dynamic short-term slope failure based on 7-day antecedent saturation and cloudburst triggers.

---

## 2. Dataset Synthesis & Physical Rules

Both models were trained on 3,000 synthetic observations calibrated against historical Himalayan cloudburst events (such as the 2013 Kedarnath disaster and 2021 Chamoli flash floods):

- **Flash-Flood Features:**
  - `rainfall_1h_mm`: Cloudburst intensity (0–120 mm/h)
  - `rainfall_3h_mm`: 3-hour storm accumulation
  - `rainfall_6h_mm`: 6-hour cumulative rainfall
  - `rainfall_24h_mm`: 24-hour total monsoon accumulation
  - `forecast_precip_next3h_mm`: Short-term weather forecast
  - `soil_moisture_fraction`: Catchment saturation ratio (0.1–0.99)
  - `river_level_m`: Alaknanda/Mandakini river gauge height (1.0–14.0m)
  - `river_level_change_1h_m`: Rate of surge per hour (-1.5m to +5.0m/h)
  - `elevation_m`: Valley terrace height ASL
  - `slope_degrees`: Catchment slope
  - `distance_to_river_m`: Proximity to active water channel

- **Landslide Features:**
  - `slope_angle_degrees`: Angle of slope (5° to 75°, critical >30°)
  - `antecedent_rainfall_7d_mm`: 7-day pore pressure accumulation (0–350mm)
  - `rainfall_1h_mm` & `rainfall_6h_mm`: Short-term failure triggers
  - `soil_moisture_fraction`: Regolith saturation
  - `terrain_curvature`: Divergent (convex) vs convergent (concave) slope profile
  - `historical_landslide_density`: Density of past failure scars

---

## 3. Evaluation Metrics on Held-Out Test Set (15% Unseen)

To prevent data leakage, 15% (450 samples) of the dataset was strictly set aside as an unseen test set with stratified class balance. Class imbalance was addressed via `scale_pos_weight`.

### Flash-Flood Model Evaluation:
- **Model Type:** XGBoost Gradient Boosted Trees (140 estimators, max depth 5, learning rate 0.08)
- **ROC-AUC Score:** **0.9129**
- **Recall (Sensitivity):** **85.12%** (Only 18 missed flood events out of 121 actual positives)
- **Precision:** **88.79%**
- **F1 Score:** **0.8692**

#### Confusion Matrix:
```
                Predicted Negative    Predicted Positive
Actual Negative        316 (TN)               13 (FP)
Actual Positive         18 (FN)              103 (TP)
```

#### Top Feature Importances (XGBoost Gini Gain):
1. `rainfall_6h_mm`: 0.4199 (42.0% of total decision weight)
2. `rainfall_3h_mm`: 0.1649 (16.5%)
3. `rainfall_1h_mm`: 0.0601 (6.0%)
4. `river_level_change_1h_m`: 0.0579 (5.8%)
5. `distance_to_river_m`: 0.0485 (4.9%)

---

### Landslide Trigger Model Evaluation:
- **Model Type:** XGBoost Classifier (140 estimators, max depth 5, learning rate 0.08)
- **ROC-AUC Score:** **0.9349**
- **Recall (Sensitivity):** **89.88%** (151 true events detected out of 168 actual landslides)
- **Precision:** **80.32%**
- **F1 Score:** **0.8483**

#### Confusion Matrix:
```
                Predicted Negative    Predicted Positive
Actual Negative        245 (TN)               37 (FP)
Actual Positive         17 (FN)              151 (TP)
```

#### Top Feature Importances:
1. `rainfall_6h_mm`: 0.3105 (31.1%)
2. `rainfall_24h_mm`: 0.1996 (20.0%)
3. `soil_moisture_fraction`: 0.1090 (10.9%)
4. `slope_angle_degrees`: 0.0954 (9.5%)
5. `historical_landslide_density`: 0.0593 (5.9%)

---

## 4. SHAP Explainability Verification

During extreme cloudburst testing (`rainfall_6h_mm = 155mm`, `river_surge = +1.8m/h`):
- `shap.TreeExplainer` computed positive log-odds contributions:
  - `+1.393` for `rainfall_6h_mm`
  - `+0.790` for `river_level_m`
  - `+0.619` for `river_level_change_1h_m`
- Under normal baseline conditions (`rainfall_6h_mm = 22mm`, `river_level = 3.2m`):
  - Flood probability evaluated to `0.025` (2.5% - Low)
  - Landslide probability evaluated to `0.016` (1.6% - Low)

---

## 5. Limitations & Operational Roadmap

1. **Current Limitation:** Trained on synthetic hydro-geotechnical physics baselines for the hackathon demonstration.
2. **Next Phase Deployment:**
   - Calibrate thresholds with historical data from the Central Water Commission (CWC) telemetry gauges at Devprayag, Rudraprayag, and Joshimath.
   - Ingest high-resolution digital elevation models (Copernicus DEM 30m) via Rasterio.
   - Integrate Geological Survey of India (GSI) National Landslide Susceptibility Mapping (NLSM) shapefiles.
