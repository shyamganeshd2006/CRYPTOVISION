from config import settings
from schemas.market import MarketResponse
from services import coingecko
from services.cache import TTLCache
from services.exchange_rate import fetch_usd_inr
from services.http_client import ApiError

cache = TTLCache()


def get_market():
    coins, fetched_at, stale = cache.get_or_fetch(
        "markets", settings.refresh_interval_seconds, coingecko.fetch_top_coins)
    try:
        rate, _, rate_stale = cache.get_or_fetch("usd_inr", 6 * 3600, fetch_usd_inr)
    except ApiError:
        rate, rate_stale = None, False  # still show USD prices

    if rate:
        coins = [c.model_copy(update={"price_inr": c.price_usd * rate.rate})
                 for c in coins]

    return MarketResponse(
        coins=coins,
        usd_inr_rate=rate.rate if rate else None,
        rate_date=rate.rate_date if rate else None,
        fetched_at=fetched_at,
        is_stale=stale or rate_stale,
    )


def _cached_series(kind, fetch, coin_id, days):
    ttl = settings.refresh_interval_seconds if days == 1 else 3600
    data, _, _ = cache.get_or_fetch(
        (kind, coin_id, days), ttl, lambda: fetch(coin_id, days))
    return data


def get_history(coin_id, days):
    return _cached_series("history", coingecko.fetch_history, coin_id, days)


def get_ohlc(coin_id, days):
    return _cached_series("ohlc", coingecko.fetch_ohlc, coin_id, days)