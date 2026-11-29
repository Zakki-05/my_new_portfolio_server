"""Health check router."""
from datetime import UTC, datetime

from fastapi import APIRouter

from app.core.config import settings
from app.core.database import engine
from app.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check():
    db_status = "connected" if engine else "not configured"
    return HealthResponse(
        status="ok",
        version="1.0.0",
        env=settings.app_env,
        database=db_status,
        timestamp=datetime.now(UTC),
    )
