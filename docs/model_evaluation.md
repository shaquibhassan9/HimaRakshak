# HimaRakshak Machine Learning Models & Evaluation

This document outlines the training pipelines, feature schemas, holdout test metrics, confusion matrices, and explainability implementations for the Flash-Flood and Landslide models.

---

## 1. Flash-Flood Prediction Model

### Model Specification:
- **Algorithm:** XGBoost Classifier (v2.1)
- **Version:** `1.0.0`
- **Target Label:** Binary indicator ($0$: Normal Flow, $1$: Inundation / Flash Surge Threshold Exceeded)
- **Feature Vector (11 inputs):**
  1. `rainfall_1h_mm`: 1-hour intense precipitation (mm)
  2. `rainfall_3h_mm`: 3-hour accumulated precipitation (mm)
  3. `rainfall_6h_mm`: 6-hour sustained precipitation (mm)
  4. `rainfall_24h_mm`: 24-hour total precipitation (mm)
  5. `forecast_precip_next3h_mm`: Near-term forecast rainfall (mm)
  6. `soil_moisture_fraction`: Antecedent soil moisture saturation ($0.0 - 1.0$)
  7. `river_level_m`: Active river stage height (m)
  8. `river_level_change_1h_m`: Hourly surge rate of river stage (m/h)
  9. `elevation_m`: Terrain elevation (m ASL)
  10. `slope_degrees`: Surrounding valley slope gradient (°)
  11. `distance_to_river_m`: Proximity to active river channel (m)

### Holdout Test Metrics:
- **Accuracy:** 93.1%
- **Precision:** 88.8%
- **Recall:** 85.1%
- **F1-Score:** 86.9%
- **ROC-AUC:** 0.913

### Confusion Matrix (Test Split $N=450$):
$$\begin{pmatrix} 316 & 13 \\ 18 & 103 \end{pmatrix}$$
- **True Negatives (TN):** 316
- **False Positives (FP - False Alarms):** 13
- **False Negatives (FN - Missed Surges):** 18
- **True Positives (TP - Correct Warnings):** 103

### Feature Importance (XGBoost Gain):
1. `rainfall_6h_mm`: **42.0%**
2. `rainfall_3h_mm`: **16.5%**
3. `rainfall_1h_mm`: **6.0%**
4. `river_level_change_1h_m`: **5.8%**
5. `distance_to_river_m`: **4.8%**
6. `river_level_m`: **4.8%**
7. `soil_moisture_fraction`: **4.4%**

---

## 2. Landslide Prediction Model

### Model Specification:
- **Algorithm:** XGBoost Landslide Classifier (v2.1)
- **Version:** `1.0.0`
- **Dual Outputs:**
  1. **Dynamic Trigger Probability ($P_{\text{trigger}}$):** Probability of immediate slope failure over the next 6–12 hours.
  2. **Static Susceptibility Score ($S_{\text{terrain}}$):** Inherent structural vulnerability of the rock/soil mass.
- **Feature Vector (10 inputs):**
  1. `rainfall_1h_mm`: 1-hour intense rain (mm)
  2. `rainfall_3h_mm`: 3-hour accumulated rain (mm)
  3. `rainfall_6h_mm`: 6-hour sustained rain (mm)
  4. `rainfall_24h_mm`: 24-hour total rain (mm)
  5. `antecedent_rainfall_7d_mm`: 7-day cumulative saturation (mm)
  6. `soil_moisture_fraction`: Volumetric soil moisture ($0.0 - 1.0$)
  7. `slope_angle_degrees`: Surface inclination (°)
  8. `elevation_m`: Elevation above sea level (m)
  9. `terrain_curvature`: Planar convexity/concavity ($-5.0$ to $+5.0$)
  10. `historical_landslide_density`: Spatial density of past events ($0.0 - 1.0$)

### Holdout Test Metrics:
- **Accuracy:** 88.0%
- **Precision:** 80.3%
- **Recall:** 89.9%
- **F1-Score:** 84.8%
- **ROC-AUC:** 0.935

### Confusion Matrix (Test Split $N=450$):
$$\begin{pmatrix} 245 & 37 \\ 17 & 151 \end{pmatrix}$$
- **True Negatives (TN):** 245
- **False Positives (FP):** 37
- **False Negatives (FN):** 17 (Minimized for life-safety priority)
- **True Positives (TP):** 151

### Feature Importance (XGBoost Gain):
1. `rainfall_6h_mm`: **31.0%**
2. `rainfall_24h_mm`: **20.0%**
3. `soil_moisture_fraction`: **10.9%**
4. `slope_angle_degrees`: **9.5%**
5. `historical_landslide_density`: **5.9%**
6. `rainfall_3h_mm`: **5.7%**
7. `antecedent_rainfall_7d_mm`: **5.4%**

---

## 3. Explainable AI (SHAP)

Both models integrate `shap.TreeExplainer` to compute exact additive feature attribution values for each individual prediction:
$$f(x) = \phi_0 + \sum_{i=1}^M \phi_i(x)$$
Where:
- $\phi_0$ is the base expected value.
- $\phi_i(x)$ is the SHAP value indicating how feature $i$ increases or decreases the estimated disaster risk.

The top positive and negative drivers are rendered directly in the user interface, providing disaster officers with understandable causal reasoning (e.g., *"Sustained 6h rainfall of 145mm pushed risk into WARNING category, while low 24h antecedent rainfall partially mitigated deep-seated failure"*).

---

## 4. Scientific Limitations & Operational Constraints

1. **Demonstration Training Baseline:** The initial models are trained on calibrated synthetic Himalayan physical baselines reproducing verified hydro-meteorological response curves.
2. **Operational Sign-Off Requirements:**
   - Flash-Flood model operational deployment requires calibration against Central Water Commission (CWC) telemetry river gauges.
   - Landslide model operational deployment requires ingestion of the National Landslide Susceptibility Mapping (NLSM) database maintained by the Geological Survey of India (GSI).
