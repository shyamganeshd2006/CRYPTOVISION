from fastapi import APIRouter, HTTPException, Query

from services.insight_service import get_insights, list_quality
from services.http_client import ApiError


router = APIRouter(prefix="/api", tags=["insights"])
@router.get("/quality")
def quality(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100)):
    return list_quality(page, page_size)

@router.get("/insights")
def insights():
    try:
        return get_insights()
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except ApiError as exc:
        raise HTTPException(503, f"Data provider unavailable: {exc}")