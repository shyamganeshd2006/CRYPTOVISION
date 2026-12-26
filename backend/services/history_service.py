import pandas as pd

from analytics.compare import relative_performance
from analytics.portfolio import rate_on
from services.fx_history import get_usd_inr_series
from services.market_service import get_history, get_ohlc

FREQUENCY = {1: "1h", 7: "2h", 30: "12h", 90: "1D", 365: "1D"}


def _factors(items, currency):
    """One conversion factor per item, using the rate on that date."""
    if currency == "USD" or not items:
        return [1.0] * len(items)
    rates = get_usd_inr_series(items[0].timestamp.date())
    return [rate_on(rates, item.timestamp.date()) for item in items]


def history(coin_id, days, currency):
    points = get_history(coin_id, days)
    return [{
        "timestamp": p.timestamp,
        "price": p.price_usd * f,
        "market_cap": None if p.market_cap_usd is None else p.market_cap_usd * f,
        "volume": None if p.volume_usd is None else p.volume_usd * f,
    } for p, f in zip(points, _factors(points, currency))]


def ohlc(coin_id, days, currency):
    candles = get_ohlc(coin_id, days)
    return [{
        "timestamp": c.timestamp,
        "open": c.open * f, "high": c.high * f, "low": c.low * f, "close": c.close * f,
    } for c, f in zip(candles, _factors(candles, currency))]


def compare(coin_ids, days, currency):
    series = {coin: pd.Series({row["timestamp"]: row["price"]
                               for row in history(coin, days, currency)})
              for coin in coin_ids}
    return relative_performance(series, FREQUENCY[days])