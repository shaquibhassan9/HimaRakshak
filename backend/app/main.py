"""
HimaRakshak Backend Application Entry Point.
FastAPI Application integrating ML hazard predictors, GIS exposure analysis,
NetworkX dynamic evacuation router, Google Maps Weather, and Alert Management.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import health, weather, predictions, hazards, evacuation, alerts, demo

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=" * 60)
    print(f"Starting {settings.PROJECT_NAME} (v{settings.VERSION})")
    print(f"Active Mode: {settings.APP_MODE.upper()}")
    print(f"Study Corridor: {settings.DEFAULT_REGION_NAME}")
    print("=" * 60)
    yield
    print("Shutting down HimaRakshak backend...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "AI-Powered Multi-Hazard Early Warning and Dynamic Evacuation System "
        "for India's Hilly Regions (SIH Hackathon Prototype). "
        "Provides probabilistic flash-flood and landslide predictions, SHAP explanations, "
        "GIS exposure telemetry, and NetworkX dynamic evacuation routing."
    ),
    lifespan=lifespan
)

# Configure CORS (explicit env origins + scoped HimaRakshak Render/Vercel subdomains)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_origin_regex=r"^https://himarakshak[a-zA-Z0-9-]*\.(vercel\.app|onrender\.com)$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(health.router, prefix=settings.API_PREFIX)
app.include_router(weather.router, prefix=settings.API_PREFIX)
app.include_router(predictions.router, prefix=settings.API_PREFIX)
app.include_router(hazards.router, prefix=settings.API_PREFIX)
app.include_router(evacuation.router, prefix=settings.API_PREFIX)
app.include_router(alerts.router, prefix=settings.API_PREFIX)
app.include_router(demo.router, prefix=settings.API_PREFIX)

@app.get("/")
def root_redirect():
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs_url": "/docs",
        "api_health": f"{settings.API_PREFIX}/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
