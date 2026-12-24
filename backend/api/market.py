from fastapi import APIRouter, HTTPException, Path

from services import market_service
from services.http_client import ApiError

router = APIRouter(prefix="/api", tags=["market"])
ALLOWED_DAYS = {1, 7, 30, 90, 365}
COIN_ID = Path(pattern="^[a-z0-9-]+$")


def _call(func, *args):
    try:
        return func(*args)
    except ApiError as exc:
        if exc.status_code == 404:
            raise HTTPException(404, "Coin not found")
        raise HTTPException(503, f"Data provider unavailable: {exc}")


def _check_days(days):
    if days not in ALLOWED_DAYS:
        raise HTTPException(422, "days must be 1, 7, 30, 90 or 365")


@router.get("/market")
def market():
    return _call(market_service.get_market)


@router.get("/coins/{coin_id}/history")
def history(coin_id: str = COIN_ID, days: int = 30):
    _check_days(days)
    return _call(market_service.get_history, coin_id, days)


@router.get("/coins/{coin_id}/ohlc")
def ohlc(coin_id: str = COIN_ID, days: int = 30):
    _check_days(days)
    return _call(market_service.get_ohlc, coin_id, days)