"""
Flood Prediction Service for estimating flash-flood risk.
"""
from app.models.flood_model import flood_model_instance
from app.schemas import FloodPredictionRequest, FloodPredictionResponse

class FloodService:
    def predict_flood(self, req: FloodPredictionRequest) -> FloodPredictionResponse:
        return flood_model_instance.predict(req)

flood_service = FloodService()
