from datetime import timedelta

import pandas as pd

from services.http_client import ApiError, get_json
from services.market_service import cache


def get_usd_inr_series(first_date):
    start = first_date - timedelta(days=10)  # covers weekends and holidays

    def fetch():
        data = get_json(f"https://api.frankfurter.dev/v1/{start.isoformat()}..",
                        params={"base": "USD", "symbols": "INR"})
        try:
            return pd.Series({pd.Timestamp(day): float(r["INR"])
                              for day, r in data["rates"].items()}).sort_index()
        except (KeyError, ValueError, TypeError):
            raise ApiError("Unexpected exchange rate history")

    series, _, _ = cache.get_or_fetch(("fx", start), 6 * 3600, fetch)
    return series