from fastapi import APIRouter, Depends
from datetime import datetime, timezone

from app.models.schemas import HealthResponse
from app.core.config import get_settings


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint - returns model version and uptime."""
    from app.main import START_TIME, MODEL_VERSION
    import time

    settings = get_settings()
    uptime_seconds = int(time.time() - START_TIME) if START_TIME else 0

    return HealthResponse(
        status="healthy",
        model_version=MODEL_VERSION,
        uptime_seconds=uptime_seconds,
        environment=settings.app_env,
        timestamp=datetime.now(timezone.utc).isoformat()
    )