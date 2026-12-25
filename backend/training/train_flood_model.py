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
REAL_FLOOD_CSV = DATA_DIR / "real_flood_training.csv"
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


def load_real_flood_dataset() -> pd.DataFrame:
    """
    Load the real historical Uttarakhand flood training CSV prepared in Step 3.
    Validates that all 11 expected input columns + 'flood_event' exist with no nulls.
    """
    if not REAL_FLOOD_CSV.exists():
        raise FileNotFoundError(
            f"Real flood dataset not found at {REAL_FLOOD_CSV}. "
            "Run backend/training/prepare_uttarakhand_dataset.py first."
        )

    df = pd.read_csv(REAL_FLOOD_CSV)
    expected_cols = FEATURE_NAMES + ["flood_event"]
    missing_cols = [c for c in expected_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns in {REAL_FLOOD_CSV.name}: {missing_cols}")

    null_count = int(df[expected_cols].isna().sum().sum())
    if null_count > 0:
        raise ValueError(f"Found {null_count} missing values in {REAL_FLOOD_CSV.name}.")

    return df


def train_and_evaluate():
    print("=" * 60)
    print("HimaRakshak: Training Flash-Flood Model on Real Uttarakhand Data")
    print("=" * 60)

    df = load_real_flood_dataset()
    print(f"Loaded real Uttarakhand flood dataset from {REAL_FLOOD_CSV.name} with shape: {df.shape}")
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
        "version": "2.0.0-uttarakhand",
        "dataset_type": (
            "Real historical Uttarakhand multi-district dataset "
            "(India Flood Inventory 1967-2023 + Open-Meteo Historical Weather & GloFAS River Discharge, "
            "2013-2023 across all 13 districts)"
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
            "Trained on real historical Uttarakhand flood events (2013-2023) paired with "
            "Open-Meteo ERA5 weather and GloFAS river discharge reanalysis across 13 district stations. "
            "Operational deployment should be calibrated against live Central Water Commission (CWC) telemetry gauges."
        )
    }
    
    with open(METADATA_OUT, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Evaluation metadata written to: {METADATA_OUT}")
    return model

if __name__ == "__main__":
    train_and_evaluate()
