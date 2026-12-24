from config import settings
from schemas.market import Candle, CoinMarket, PricePoint
from services.http_client import ApiError, get_json

BASE_URL = "https://api.coingecko.com/api/v3"


def _get(path, params):
    headers = {"x-cg-demo-api-key": settings.coingecko_api_key.get_secret_value()}
    return get_json(BASE_URL + path, params=params, headers=headers)


def fetch_top_coins():
    data = _get("/coins/markets", {
        "vs_currency": "usd", "order": "market_cap_desc",
        "per_page": 10, "page": 1, "price_change_percentage": "24h,7d",
    })
    try:
        return [CoinMarket.model_validate(row) for row in data]
    except (ValueError, TypeError):
        raise ApiError("Unexpected market data")


def fetch_history(coin_id, days):
    data = _get(f"/coins/{coin_id}/market_chart", {"vs_currency": "usd", "days": days})
    try:
        caps = dict(data["market_caps"])
        volumes = dict(data["total_volumes"])
        return [
            PricePoint(timestamp=ts / 1000, price_usd=price,
                       market_cap_usd=caps.get(ts), volume_usd=volumes.get(ts))
            for ts, price in data["prices"]
        ]
    except (KeyError, ValueError, TypeError):
        raise ApiError("Unexpected history data")


def fetch_ohlc(coin_id, days):
    data = _get(f"/coins/{coin_id}/ohlc", {"vs_currency": "usd", "days": days})
    try:
        return [Candle(timestamp=t / 1000, open=o, high=h, low=l, close=c)
                for t, o, h, l, c in data]
    except (ValueError, TypeError):
        raise ApiError("Unexpected OHLC data")