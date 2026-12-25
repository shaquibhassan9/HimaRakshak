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
REAL_LANDSLIDE_CSV = DATA_DIR / "real_landslide_training.csv"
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


def load_real_landslide_dataset() -> pd.DataFrame:
    """
    Load the real historical Uttarakhand landslide training CSV prepared in Step 3.
    Validates that all 10 expected input columns + 'landslide_event' exist with no nulls.
    """
    if not REAL_LANDSLIDE_CSV.exists():
        raise FileNotFoundError(
            f"Real landslide dataset not found at {REAL_LANDSLIDE_CSV}. "
            "Run backend/training/prepare_uttarakhand_dataset.py first."
        )

    df = pd.read_csv(REAL_LANDSLIDE_CSV)
    expected_cols = FEATURE_NAMES + ["landslide_event"]
    missing_cols = [c for c in expected_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns in {REAL_LANDSLIDE_CSV.name}: {missing_cols}")

    null_count = int(df[expected_cols].isna().sum().sum())
    if null_count > 0:
        raise ValueError(f"Found {null_count} missing values in {REAL_LANDSLIDE_CSV.name}.")

    return df


def train_and_evaluate():
    print("=" * 60)
    print("HimaRakshak: Training Landslide Model on Real Uttarakhand Data")
    print("=" * 60)

    df = load_real_landslide_dataset()
    print(f"Loaded real Uttarakhand landslide dataset from {REAL_LANDSLIDE_CSV.name} with shape: {df.shape}")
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
        "version": "2.0.0-uttarakhand",
        "dataset_type": (
            "Real historical Uttarakhand landslide dataset "
            "(NASA Global Landslide Catalog filtered to Uttarakhand + Open-Meteo Historical Weather & "
            "Copernicus DEM Elevation, 2013-2023 across all 13 districts)"
        ),
        "features": FEATURE_NAMES,
        "test_metrics": {
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "roc_auc": roc_auc,
            "confusion_matrix": cm
        },
        "feature_importances": importances,
        "limitations": (
            "Trained on real historical Uttarakhand landslide events (2013-2023) from the NASA Global Landslide Catalog "
            "paired with Open-Meteo ERA5 weather and Copernicus DEM terrain across 13 district stations. "
            "Operational deployment should integrate high-resolution Geological Survey of India (GSI) slope inventories."
        )
    }
    
    with open(METADATA_OUT, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Evaluation metadata written to: {METADATA_OUT}")
    return model

if __name__ == "__main__":
    train_and_evaluate()
