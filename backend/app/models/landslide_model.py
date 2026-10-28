"""
Landslide model wrapper with susceptibility scoring, SHAP explainability, and plain-language interpretation.
"""
import joblib
import numpy as np
from datetime import datetime, timezone
from pathlib import Path
from app.config import settings
from app.schemas import LandslidePredictionRequest, LandslidePredictionResponse, ContributingFeature

FEATURE_DESCRIPTIONS = {
    "rainfall_1h_mm": "Intense 1-hour rainfall trigger",
    "rainfall_3h_mm": "3-hour accumulated rainfall",
    "rainfall_6h_mm": "6-hour storm rainfall",
    "rainfall_24h_mm": "24-hour total rainfall",
    "antecedent_rainfall_7d_mm": "7-day cumulative antecedent rainfall (pore pressure)",
    "soil_moisture_fraction": "Regolith saturation fraction",
    "slope_angle_degrees": "Topographic slope angle",
    "elevation_m": "Slope facet elevation",
    "terrain_curvature": "Slope profile curvature (divergence/convergence)",
    "historical_landslide_density": "Historical landslide scar density"
}

class LandslidePredictionModel:
    def __init__(self):
        self.model = None
        self.feature_names = []
        self.model_type = "Baseline Model"
        self.thresholds = {"low": 0.25, "moderate": 0.50, "high": 0.75, "critical": 0.90}
        self.explainer = None
        self._load()

    def _load(self):
        if settings.LANDSLIDE_MODEL_PATH.exists():
            try:
                artifact = joblib.load(settings.LANDSLIDE_MODEL_PATH)
                self.model = artifact["model"]
                self.feature_names = artifact["feature_names"]
                self.model_type = artifact.get("model_type", "XGBoost Landslide Classifier v2.1")
                self.thresholds = artifact.get("thresholds", self.thresholds)
                
                try:
                    import shap
                    self.explainer = shap.TreeExplainer(self.model)
                except Exception:
                    self.explainer = None
            except Exception as e:
                print(f"[WARN] Error loading landslide model artifact: {e}")
                self.model = None

    def predict(self, req: LandslidePredictionRequest) -> LandslidePredictionResponse:
        now = datetime.now(timezone.utc)
        
        values = [
            req.rainfall_1h_mm,
            req.rainfall_3h_mm,
            req.rainfall_6h_mm,
            req.rainfall_24h_mm,
            req.antecedent_rainfall_7d_mm,
            req.soil_moisture_fraction,
            req.slope_angle_degrees,
            req.elevation_m,
            req.terrain_curvature,
            req.historical_landslide_density
        ]
        
        # Calculate static susceptibility score (inherent terrain vulnerability)
        # based on slope angle (>30 deg), historical scars, and elevation
        susceptibility = float(np.clip(
            (max(0.0, req.slope_angle_degrees - 15.0) / 35.0) * 0.5 +
            req.historical_landslide_density * 0.3 +
            (req.elevation_m / 3000.0) * 0.2,
            0.05, 0.98
        ))

        if self.model is None:
            prob = float(np.clip(susceptibility * 0.5 + (req.rainfall_6h_mm / 100.0) * 0.5, 0.01, 0.99))
            model_info = "Heuristic Baseline Fallback"
        else:
            X = np.array([values])
            prob = float(self.model.predict_proba(X)[0, 1])
            model_info = self.model_type

        # Categorization based on demonstration thresholds
        if prob < 0.25:
            category = "Low"
        elif prob < 0.50:
            category = "Moderate"
        elif prob < 0.75:
            category = "High"
        else:
            category = "Critical"

        # Explainability
        contributing: list[ContributingFeature] = []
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
            except Exception:
                contributing = []

        if not contributing and hasattr(self.model, "feature_importances_"):
            for feat_name, imp, val in zip(self.feature_names, self.model.feature_importances_, values):
                contributing.append(ContributingFeature(
                    feature=feat_name,
                    label=FEATURE_DESCRIPTIONS.get(feat_name, feat_name),
                    value=round(float(val), 2),
                    importance=round(float(imp), 4),
                    direction="increases_risk" if val > 20 else "decreases_risk"
                ))

        contributing.sort(key=lambda x: x.importance, reverse=True)

        # Plain language explanation synthesis
        explanation_sentences = []
        top_factors = [c for c in contributing if c.direction == "increases_risk"][:3]
        if category in ["High", "Critical"]:
            factors_text = ", ".join([f"{f.label} ({f.value})" for f in top_factors])
            explanation_sentences.append(
                f"Short-term landslide event risk is {category} driven by {factors_text}."
            )
            if req.slope_angle_degrees > 30:
                explanation_sentences.append(
                    f"Steep slope angle ({req.slope_angle_degrees:.1f}°) coupled with 7-day antecedent saturation ({req.antecedent_rainfall_7d_mm:.0f} mm) weakens shear strength."
                )
        else:
            explanation_sentences.append(
                f"Landslide event trigger probability is currently {category}. Terrain susceptibility is scored at {susceptibility:.2f}."
            )

        limitations = (
            "Model distinguishes between static slope susceptibility and dynamic short-term rainfall triggering. "
            "Predictions indicate probabilistic slope instability risk within a 6-hour window and do not pinpoint exact failure time or volume. "
            "Consult Geological Survey of India (GSI) bulletins for official alerts."
        )

        return LandslidePredictionResponse(
            estimated_probability=round(prob, 4),
            susceptibility_score=round(susceptibility, 4),
            risk_category=category,
            contributing_features=contributing[:6],
            model_name=model_info,
            model_version="1.0.0",
            data_source="Trained XGBoost / Geotechnical Parameter Ensemble (Demo)",
            prediction_timestamp=now,
            limitations=limitations,
            plain_explanation=" ".join(explanation_sentences)
        )

landslide_model_instance = LandslidePredictionModel()
