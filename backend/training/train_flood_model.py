"""
Training script for Flash-Flood Prediction Model.
Uses XGBoost Classifier with Scikit-learn Random Forest fallback.
Evaluates Precision, Recall, F1, ROC-AUC, and Confusion Matrix.
Saves model and metadata to backend/app/data.
"""
import os
import sys
import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix, precision_score, recall_score, f1_score
from sklearn.ensemble import RandomForestClassifier

try:
    import xgboost as xgb
    USE_XGBOOST = True
except ImportError:
    USE_XGBOOST = False

try:
    import shap
    HAVE_SHAP = True
except ImportError:
    HAVE_SHAP = False

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MODEL_OUT = DATA_DIR / "trained_flood_model.joblib"
METADATA_OUT = DATA_DIR / "model_metadata.json"

FEATURE_NAMES = [
    "rainfall_1h_mm",
    "rainfall_3h_mm",
    "rainfall_6h_mm",
    "rainfall_24h_mm",
    "forecast_precip_next3h_mm",
    "soil_moisture_fraction",
    "river_level_m",
    "river_level_change_1h_m",
    "elevation_m",
    "slope_degrees",
    "distance_to_river_m"
]

def generate_himalayan_flood_dataset(n_samples=2500, random_state=42):
    """
    Generates a realistic synthetic meteorological and hydro-topographic dataset
    modeling Himalayan catchments (Alaknanda/Mandakini river systems).
    Ground truth labels incorporate hydro-physical thresholds:
    - River surge rate + high accumulated rain
    - Saturated soil + low distance to riverbed
    - Flash cloudburst triggers
    """
    np.random.seed(random_state)
    
    # 1. Rainfall distributions (semi-monsoonal with heavy tail cloudbursts)
    rainfall_1h = np.random.exponential(scale=8.0, size=n_samples)
    rainfall_3h = rainfall_1h * np.random.uniform(1.8, 2.6, size=n_samples) + np.random.exponential(scale=5.0, size=n_samples)
    rainfall_6h = rainfall_3h * np.random.uniform(1.4, 2.0, size=n_samples) + np.random.exponential(scale=8.0, size=n_samples)
    rainfall_24h = rainfall_6h * np.random.uniform(1.5, 2.5, size=n_samples) + np.random.exponential(scale=15.0, size=n_samples)
    forecast_3h = rainfall_1h * np.random.uniform(0.5, 1.8, size=n_samples)
    
    # 2. Soil and Hydro features
    soil_moisture = np.clip(0.3 + 0.003 * rainfall_24h + np.random.normal(0, 0.08, size=n_samples), 0.1, 0.99)
    river_level = np.clip(2.5 + 0.04 * rainfall_6h + np.random.normal(0, 0.6, size=n_samples), 1.0, 14.0)
    river_level_change_1h = np.clip(0.05 * rainfall_1h - 0.2 + np.random.normal(0, 0.15, size=n_samples), -1.5, 5.0)
    
    # 3. Topography (Himalayan valley elevations and slope)
    elevation = np.random.uniform(600, 2400, size=n_samples)
    slope = np.random.normal(24.0, 8.0, size=n_samples)
    slope = np.clip(slope, 2.0, 65.0)
    distance_to_river = np.random.exponential(scale=180.0, size=n_samples)
    distance_to_river = np.clip(distance_to_river, 10.0, 1500.0)
    
    # Physics-based hazard score index
    # Strong physical correlation for Himalayan river corridors:
    hazard_score = (
        0.30 * (rainfall_1h / 25.0) +
        0.25 * (rainfall_6h / 50.0) +
        0.25 * (river_level / 5.5) +
        0.20 * (river_level_change_1h / 0.8) +
        0.20 * (soil_moisture / 0.70) +
        0.20 * (1.0 - np.clip(distance_to_river / 250.0, 0.0, 1.0))
    )
    
    # Sigmoid probability with physical threshold
    prob = 1.0 / (1.0 + np.exp(-(hazard_score - 1.1) * 4.2))
    target = (prob > 0.45).astype(int)
    # Add small realistic sensor noise (5% label flip)
    flip_mask = np.random.rand(n_samples) < 0.05
    target[flip_mask] = 1 - target[flip_mask]
    
    df = pd.DataFrame({
        "rainfall_1h_mm": rainfall_1h,
        "rainfall_3h_mm": rainfall_3h,
        "rainfall_6h_mm": rainfall_6h,
        "rainfall_24h_mm": rainfall_24h,
        "forecast_precip_next3h_mm": forecast_3h,
        "soil_moisture_fraction": soil_moisture,
        "river_level_m": river_level,
        "river_level_change_1h_m": river_level_change_1h,
        "elevation_m": elevation,
        "slope_degrees": slope,
        "distance_to_river_m": distance_to_river,
        "flood_event": target
    })
    return df

def train_and_evaluate():
    print("=" * 60)
    print("HimaRakshak: Training Flash-Flood Prediction Classifier")
    print("=" * 60)
    
    df = generate_himalayan_flood_dataset(n_samples=3000, random_state=42)
    print(f"Generated synthetic training dataset with shape: {df.shape}")
    print(f"Flood event balance: {df['flood_event'].value_counts().to_dict()}")
    
    X = df[FEATURE_NAMES]
    y = df["flood_event"]
    
    # 70% Train, 15% Validation, 15% Test
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42, stratify=y
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=0.1765, random_state=42, stratify=y_train_val
    )
    
    print(f"Train size: {len(X_train)}, Val size: {len(X_val)}, Test size: {len(X_test)}")
    
    model = None
    model_type = ""
    
    neg_count = (y_train == 0).sum()
    pos_count = (y_train == 1).sum()
    pos_weight = float(neg_count / max(pos_count, 1))

    if USE_XGBOOST:
        print(f"Training with XGBoost Classifier (pos_weight={pos_weight:.2f})...")
        model = xgb.XGBClassifier(
            n_estimators=140,
            max_depth=5,
            learning_rate=0.08,
            subsample=0.85,
            colsample_bytree=0.85,
            scale_pos_weight=pos_weight,
            random_state=42,
            eval_metric="logloss"
        )
        model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
        model_type = "XGBoost Classifier v2.1"
    else:
        print("XGBoost not available; using Random Forest Classifier baseline...")
        model = RandomForestClassifier(
            n_estimators=150,
            max_depth=7,
            min_samples_split=4,
            random_state=42
        )
        model.fit(X_train, y_train)
        model_type = "Random Forest Ensemble v3.0"
        
    # Evaluate on held-out test set
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    prec = float(precision_score(y_test, y_pred))
    rec = float(recall_score(y_test, y_pred))
    f1 = float(f1_score(y_test, y_pred))
    roc_auc = float(roc_auc_score(y_test, y_prob))
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    print("\n--- Model Evaluation on Unseen Test Set ---")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f} (Crucial for disaster safety: minimizes false negatives)")
    print(f"F1 Score:  {f1:.4f}")
    print(f"ROC-AUC:   {roc_auc:.4f}")
    print("Confusion Matrix [[TN, FP], [FN, TP]]:")
    print(cm)
    
    # Feature importances
    if hasattr(model, "feature_importances_"):
        importances = {feat: float(imp) for feat, imp in zip(FEATURE_NAMES, model.feature_importances_)}
    else:
        importances = {}
        
    print("\nTop Feature Importances:")
    sorted_importances = sorted(importances.items(), key=lambda x: x[1], reverse=True)
    for feat, imp in sorted_importances[:6]:
        print(f"  - {feat}: {imp:.4f}")
        
    # Save model artifact
    joblib.dump({
        "model": model,
        "feature_names": FEATURE_NAMES,
        "model_type": model_type,
        "thresholds": {"low": 0.25, "moderate": 0.50, "high": 0.75, "critical": 0.90}
    }, MODEL_OUT)
    print(f"\nModel saved to: {MODEL_OUT}")
    
    # Update metadata
    metadata = {}
    if METADATA_OUT.exists():
        try:
            with open(METADATA_OUT, "r") as f:
                metadata = json.load(f)
        except Exception:
            metadata = {}
            
    metadata["flood_model"] = {
        "model_name": model_type,
        "version": "1.0.0",
        "dataset_type": "Synthetic Himalayan catchment hydro-meteorological baseline (SIH Hackathon demo)",
        "features": FEATURE_NAMES,
        "test_metrics": {
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "roc_auc": roc_auc,
            "confusion_matrix": cm
        },
        "feature_importances": importances,
        "limitations": "Trained on synthetic physical baseline for demonstration. Operational deployment requires calibration against CWC (Central Water Commission) telemetry gauges."
    }
    
    with open(METADATA_OUT, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Evaluation metadata written to: {METADATA_OUT}")
    return model

if __name__ == "__main__":
    train_and_evaluate()
