"""
Flash-flood model wrapper with SHAP explainability and plain-language interpretation.
"""
import joblib
import numpy as np
from datetime import datetime, timezone
from pathlib import Path
from app.config import settings
from app.schemas import FloodPredictionRequest, FloodPredictionResponse, ContributingFeature

FEATURE_DESCRIPTIONS = {
    "rainfall_1h_mm": "Intense 1-hour cloudburst precipitation",
    "rainfall_3h_mm": "Accumulated 3-hour rainfall",
    "rainfall_6h_mm": "Sustained 6-hour monsoon precipitation",
    "rainfall_24h_mm": "24-hour total precipitation",
    "forecast_precip_next3h_mm": "Forecast rainfall for next 3 hours",
    "soil_moisture_fraction": "Soil saturation fraction",
    "river_level_m": "Alaknanda/Mandakini river gauge height",
    "river_level_change_1h_m": "River stage surge rate per hour",
    "elevation_m": "Valley terrace elevation",
    "slope_degrees": "Surrounding slope gradient",
    "distance_to_river_m": "Proximity to active river channel"
}

class FloodPredictionModel:
    def __init__(self):
        self.model = None
        self.feature_names = []
        self.model_type = "Baseline Model"
        self.thresholds = {"low": 0.25, "moderate": 0.50, "high": 0.75, "critical": 0.90}
        self.explainer = None
        self._load()

    def _load(self):
        if settings.FLOOD_MODEL_PATH.exists():
            try:
                artifact = joblib.load(settings.FLOOD_MODEL_PATH)
                self.model = artifact["model"]
                self.feature_names = artifact["feature_names"]
                self.model_type = artifact.get("model_type", "XGBoost Classifier v2.1")
                self.thresholds = artifact.get("thresholds", self.thresholds)
                
                # Initialize SHAP explainer
                try:
                    import shap
                    self.explainer = shap.TreeExplainer(self.model)
                except Exception:
                    self.explainer = None
            except Exception as e:
                print(f"[WARN] Error loading flood model artifact: {e}")
                self.model = None

    def predict(self, req: FloodPredictionRequest) -> FloodPredictionResponse:
        now = datetime.now(timezone.utc)
        
        # Build vector
        values = [
            req.rainfall_1h_mm,
            req.rainfall_3h_mm,
            req.rainfall_6h_mm,
            req.rainfall_24h_mm,
            req.forecast_precip_next3h_mm,
            req.soil_moisture_fraction,
            req.river_level_m,
            req.river_level_change_1h_m,
            req.elevation_m,
            req.slope_degrees,
            req.distance_to_river_m
        ]
        
        if self.model is None:
            # Fallback heuristic calculation if model file not yet loaded
            heuristic_prob = min(0.99, max(0.01, (req.rainfall_6h_mm / 100.0) * 0.4 + (req.river_level_m / 10.0) * 0.4))
            prob = float(heuristic_prob)
            model_info = "Heuristic Baseline Fallback"
        else:
            X = np.array([values])
            prob = float(self.model.predict_proba(X)[0, 1])
            model_info = self.model_type

        # Categorization based on calibrated demonstration thresholds
        if prob < 0.25:
            category = "Low"
        elif prob < 0.50:
            category = "Moderate"
        elif prob < 0.75:
            category = "High"
        else:
            category = "Critical"

        # Explainability: SHAP or Feature Importances
        contributing: list[ContributingFeature] = []
        explanation_sentences = []

        if self.explainer is not None:
            try:
                X = np.array([values])
                shap_vals = self.explainer.shap_values(X)
                if isinstance(shap_vals, list):
                    sv = shap_vals[1][0]
                elif len(shap_vals.shape) == 2:
                    sv = shap_vals[0]
                else:
                    sv = shap_vals[0]

                for idx, feat_name in enumerate(self.feature_names):
                    val = float(values[idx])
                    imp = float(sv[idx])
                    direction = "increases_risk" if imp >= 0 else "decreases_risk"
                    contributing.append(ContributingFeature(
                        feature=feat_name,
                        label=FEATURE_DESCRIPTIONS.get(feat_name, feat_name),
                        value=round(val, 2),
                        importance=round(abs(imp), 4),
                        direction=direction
                    ))
            except Exception as e:
                contributing = []

        if not contributing and hasattr(self.model, "feature_importances_"):
            # Fallback to model feature importances
            for feat_name, imp, val in zip(self.feature_names, self.model.feature_importances_, values):
                contributing.append(ContributingFeature(
                    feature=feat_name,
                    label=FEATURE_DESCRIPTIONS.get(feat_name, feat_name),
                    value=round(float(val), 2),
                    importance=round(float(imp), 4),
                    direction="increases_risk" if val > 20 else "decreases_risk"
                ))

        # Sort by importance descending
        contributing.sort(key=lambda x: x.importance, reverse=True)

        # Plain language explanation synthesis
        top_factors = [c for c in contributing if c.direction == "increases_risk"][:3]
        if category in ["High", "Critical"]:
            factors_text = ", ".join([f"{f.label} ({f.value})" for f in top_factors])
            explanation_sentences.append(
                f"Flash-flood risk is elevated to {category} primarily due to {factors_text}."
            )
            if req.river_level_change_1h_m > 0.5:
                explanation_sentences.append(
                    f"Rapid river stage surge (+{req.river_level_change_1h_m:.1f} m/h) indicates active upstream runoff concentration."
                )
        else:
            explanation_sentences.append(
                f"Flash-flood risk remains at {category} level under current catchment discharge and accumulation conditions."
            )

        limitations = (
            "Model is calibrated on demonstration Himalayan hydro-meteorological catchments. "
            "Probability estimates are decision-support indicators, not certified hydrological discharge forecasts. "
            "Real-world emergency operations require ground verification from Central Water Commission (CWC) telemetry."
        )

        return FloodPredictionResponse(
            estimated_probability=round(prob, 4),
            risk_category=category,
            contributing_features=contributing[:6],
            model_name=model_info,
            model_version="1.0.0",
            data_source="Trained XGBoost / Tree Explainer Ensemble (Demo)",
            prediction_timestamp=now,
            limitations=limitations,
            plain_explanation=" ".join(explanation_sentences)
        )

flood_model_instance = FloodPredictionModel()
