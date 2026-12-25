from fastapi import APIRouter, HTTPException

from services import analytics_service as service

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _run(func, value, allowed):
    if value not in allowed:
        raise HTTPException(422, f"Value must be one of {sorted(allowed)}")
    try:
        return func(value)
    except LookupError as exc:
        raise HTTPException(404, str(exc))


@router.get("/summary")
def summary(days: int = 365):
    return _run(service.summary, days, {30, 90, 365})


@router.get("/volatility")
def volatility(window: int = 30):
    return _run(service.volatility, window, {7, 30})