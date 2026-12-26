import re
from typing import Literal

from fastapi import APIRouter, HTTPException, Path

from services import history_service, market_service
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
def history(coin_id: str = COIN_ID, days: int = 30,
            currency: Literal["USD", "INR"] = "USD"):
    _check_days(days)
    return _call(history_service.history, coin_id, days, currency)


@router.get("/coins/{coin_id}/ohlc")
def ohlc(coin_id: str = COIN_ID, days: int = 30,
         currency: Literal["USD", "INR"] = "USD"):
    _check_days(days)
    return _call(history_service.ohlc, coin_id, days, currency)


@router.get("/compare")
def compare(ids: str, days: int = 30, currency: Literal["USD", "INR"] = "USD"):
    _check_days(days)
    coins = list(dict.fromkeys(ids.split(",")))
    if len(coins) > 5 or not all(re.fullmatch("[a-z0-9-]+", c) for c in coins):
        raise HTTPException(422, "Choose 1 to 5 valid coins")
    return _call(history_service.compare, coins, days, currency)