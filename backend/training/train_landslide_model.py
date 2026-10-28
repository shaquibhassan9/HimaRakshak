"""
Training script for Landslide Susceptibility & Event Prediction Model.
Distinguishes between static terrain susceptibility (slope, curvature, historical scars)
and dynamic rainfall triggering (antecedent 7-day rain + intense 1h/6h bursts).
Evaluates with Precision, Recall, F1, ROC-AUC, and Confusion Matrix.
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

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MODEL_OUT = DATA_DIR / "trained_landslide_model.joblib"
METADATA_OUT = DATA_DIR / "model_metadata.json"

FEATURE_NAMES = [
    "rainfall_1h_mm",
    "rainfall_3h_mm",
    "rainfall_6h_mm",
    "rainfall_24h_mm",
    "antecedent_rainfall_7d_mm",
    "soil_moisture_fraction",
    "slope_angle_degrees",
    "elevation_m",
    "terrain_curvature",
    "historical_landslide_density"
]

def generate_himalayan_landslide_dataset(n_samples=2500, random_state=42):
    """
    Generates realistic geotechnical and meteorological observations for
    steep Himalayan slopes (Chamoli/Rudraprayag terrain).
    Physics triggers:
    - Steep slopes (>30-35 deg) are highly susceptible
    - High antecedent 7-day rainfall saturates shear strength
    - Short intense bursts (1h/6h) trigger slope failure
    """
    np.random.seed(random_state)
    
    # 1. Topographic features
    slope_angle = np.random.normal(32.0, 9.5, size=n_samples)
    slope_angle = np.clip(slope_angle, 5.0, 75.0)
    elevation = np.random.uniform(700, 2800, size=n_samples)
    curvature = np.random.normal(0.05, 0.45, size=n_samples) # positive = convex/divergent, negative = concave/convergent
    landslide_density = np.random.beta(2, 5, size=n_samples) # historical scars
    
    # 2. Rainfall triggers
    rainfall_1h = np.random.exponential(scale=6.5, size=n_samples)
    rainfall_3h = rainfall_1h * np.random.uniform(1.6, 2.5, size=n_samples) + np.random.exponential(scale=4.0, size=n_samples)
    rainfall_6h = rainfall_3h * np.random.uniform(1.3, 2.0, size=n_samples) + np.random.exponential(scale=7.0, size=n_samples)
    rainfall_24h = rainfall_6h * np.random.uniform(1.4, 2.3, size=n_samples) + np.random.exponential(scale=12.0, size=n_samples)
    antecedent_7d = rainfall_24h * 2.5 + np.random.exponential(scale=60.0, size=n_samples)
    
    soil_moisture = np.clip(0.35 + 0.0018 * antecedent_7d + 0.002 * rainfall_24h + np.random.normal(0, 0.06, size=n_samples), 0.15, 0.98)
    
    # Slope stability factor of safety proxy:
    # High risk when:
    # - slope_angle > 30 deg
    # - antecedent_7d > 90mm
    # - rainfall_1h > 20mm OR rainfall_6h > 45mm
    # - soil_moisture > 0.65
    # - high historical density
    susceptibility_score = (
        0.35 * (np.clip(slope_angle - 15.0, 0.0, 50.0) / 35.0) +
        0.20 * (landslide_density / 0.7) +
        0.20 * (soil_moisture / 0.75) +
        0.20 * (np.clip(antecedent_7d, 0.0, 250.0) / 160.0) +
        0.25 * (rainfall_6h / 45.0) +
        0.20 * (rainfall_1h / 25.0)
    )
    
    prob = 1.0 / (1.0 + np.exp(-(susceptibility_score - 1.1) * 4.2))
    target = (prob > 0.45).astype(int)
    # Add small realistic sensor noise (5% label flip)
    flip_mask = np.random.rand(n_samples) < 0.05
    target[flip_mask] = 1 - target[flip_mask]
    
    df = pd.DataFrame({
        "rainfall_1h_mm": rainfall_1h,
        "rainfall_3h_mm": rainfall_3h,
        "rainfall_6h_mm": rainfall_6h,
        "rainfall_24h_mm": rainfall_24h,
        "antecedent_rainfall_7d_mm": antecedent_7d,
        "soil_moisture_fraction": soil_moisture,
        "slope_angle_degrees": slope_angle,
        "elevation_m": elevation,
        "terrain_curvature": curvature,
        "historical_landslide_density": landslide_density,
        "landslide_event": target
    })
    return df

def train_and_evaluate():
    print("=" * 60)
    print("HimaRakshak: Training Landslide Prediction Classifier")
    print("=" * 60)
    
    df = generate_himalayan_landslide_dataset(n_samples=3000, random_state=42)
    print(f"Generated synthetic training dataset with shape: {df.shape}")
    print(f"Landslide event balance: {df['landslide_event'].value_counts().to_dict()}")
    
    X = df[FEATURE_NAMES]
    y = df["landslide_event"]
    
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
        model_type = "XGBoost Landslide Classifier v2.1"
    else:
        print("XGBoost not available; using Random Forest Classifier baseline...")
        model = RandomForestClassifier(
            n_estimators=150,
            max_depth=7,
            min_samples_split=4,
            random_state=42
        )
        model.fit(X_train, y_train)
        model_type = "Random Forest Landslide Ensemble v3.0"
        
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    prec = float(precision_score(y_test, y_pred))
    rec = float(recall_score(y_test, y_pred))
    f1 = float(f1_score(y_test, y_pred))
    roc_auc = float(roc_auc_score(y_test, y_prob))
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    print("\n--- Model Evaluation on Unseen Test Set ---")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    print(f"ROC-AUC:   {roc_auc:.4f}")
    print("Confusion Matrix [[TN, FP], [FN, TP]]:")
    print(cm)
    
    if hasattr(model, "feature_importances_"):
        importances = {feat: float(imp) for feat, imp in zip(FEATURE_NAMES, model.feature_importances_)}
    else:
        importances = {}
        
    print("\nTop Landslide Feature Importances:")
    sorted_importances = sorted(importances.items(), key=lambda x: x[1], reverse=True)
    for feat, imp in sorted_importances[:6]:
        print(f"  - {feat}: {imp:.4f}")
        
    joblib.dump({
        "model": model,
        "feature_names": FEATURE_NAMES,
        "model_type": model_type,
        "thresholds": {"low": 0.25, "moderate": 0.50, "high": 0.75, "critical": 0.90}
    }, MODEL_OUT)
    print(f"\nModel saved to: {MODEL_OUT}")
    
    metadata = {}
    if METADATA_OUT.exists():
        try:
            with open(METADATA_OUT, "r") as f:
                metadata = json.load(f)
        except Exception:
            metadata = {}
            
    metadata["landslide_model"] = {
        "model_name": model_type,
        "version": "1.0.0",
        "dataset_type": "Synthetic Himalayan slope stability & precipitation trigger baseline (SIH Hackathon demo)",
        "features": FEATURE_NAMES,
        "test_metrics": {
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "roc_auc": roc_auc,
            "confusion_matrix": cm
        },
        "feature_importances": importances,
        "limitations": "Trained on synthetic slope mechanics for demonstration. Operational deployment requires integration with Geological Survey of India (GSI) landslide inventory."
    }
    
    with open(METADATA_OUT, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Evaluation metadata written to: {METADATA_OUT}")
    return model

if __name__ == "__main__":
    train_and_evaluate()
