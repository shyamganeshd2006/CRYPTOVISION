from fastapi import APIRouter, HTTPException

from services.http_client import ApiError
from services.insight_service import get_insights

router = APIRouter(prefix="/api", tags=["insights"])


@router.get("/insights")
def insights():
    try:
        return get_insights()
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except ApiError as exc:
        raise HTTPException(503, f"Data provider unavailable: {exc}")