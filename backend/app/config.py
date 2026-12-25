"""
Configuration settings for HimaRakshak Early Warning System Backend.
Reads configuration from environment variables with sensible defaults.
"""
import os
from pathlib import Path
from dotenv import load_dotenv
# Resolve base directories
BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR / "app" / "data"
MODELS_DIR = BACKEND_DIR / "app" / "data"
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
class Settings:
    # Project Info
    PROJECT_NAME: str = "HimaRakshak Early Warning System"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # Environment variables
    GOOGLE_WEATHER_API_KEY: str = os.getenv("GOOGLE_WEATHER_API_KEY", "").strip()
    APP_MODE: str = os.getenv("APP_MODE", "demo").lower()
    
    # Coordinates for initial study corridor (Chamoli / Alaknanda Valley, Uttarakhand)
    DEFAULT_LAT: float = float(os.getenv("DEFAULT_LATITUDE", "30.4124"))
    DEFAULT_LON: float = float(os.getenv("DEFAULT_LONGITUDE", "79.3308"))
    DEFAULT_REGION_NAME: str = "Uttarakhand - Chamoli / Alaknanda Basin Corridor"
    
    # Paths
    DATA_PATH: Path = DATA_DIR
    FLOOD_MODEL_PATH: Path = DATA_DIR / "trained_flood_model.joblib"
    LANDSLIDE_MODEL_PATH: Path = DATA_DIR / "trained_landslide_model.joblib"
    MODEL_METADATA_PATH: Path = DATA_DIR / "model_metadata.json"
    
    GEOJSON_LOCATIONS_PATH: Path = DATA_DIR / "sample_locations.geojson"
    GEOJSON_SHELTERS_PATH: Path = DATA_DIR / "sample_shelters.geojson"
    GEOJSON_ROADS_PATH: Path = DATA_DIR / "sample_roads.geojson"
    SAMPLE_WEATHER_PATH: Path = DATA_DIR / "sample_weather.csv"
    
    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ]

settings = Settings()
