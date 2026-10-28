"""
Landslide Prediction Service for estimating terrain susceptibility and dynamic event risk.
"""
from app.models.landslide_model import landslide_model_instance
from app.schemas import LandslidePredictionRequest, LandslidePredictionResponse

class LandslideService:
    def predict_landslide(self, req: LandslidePredictionRequest) -> LandslidePredictionResponse:
        return landslide_model_instance.predict(req)

landslide_service = LandslideService()
