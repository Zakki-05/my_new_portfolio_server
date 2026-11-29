"""Analytics events endpoint."""
import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security import sanitize_text
from app.schemas import AnalyticsEventRequest

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/analytics/event", summary="Track analytics event")
async def track_event(
    data: AnalyticsEventRequest,
    db: AsyncSession | None = Depends(get_db),
):
    if not settings.enable_analytics:
        return {"status": "analytics_disabled"}

    # Sanitise inputs
    event_type = sanitize_text(data.event_type, 50)
    page_path = sanitize_text(data.page_path or "", 200) or None
    project_slug = sanitize_text(data.project_slug or "", 100) or None

    if db:
        try:
            from app.models import AnalyticsEvent
            event = AnalyticsEvent(
                event_type=event_type,
                page_path=page_path,
                project_slug=project_slug,
            )
            db.add(event)
            await db.commit()
        except Exception as e:
            logger.warning("Could not store analytics event: %s", e)

    return {"status": "ok"}
