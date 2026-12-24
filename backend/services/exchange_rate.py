from schemas.market import ExchangeRate
from services.http_client import ApiError, get_json


def fetch_usd_inr():
    data = get_json("https://api.frankfurter.dev/v1/latest",
                    params={"base": "USD", "symbols": "INR"})
    try:
        return ExchangeRate(rate=data["rates"]["INR"], rate_date=data["date"])
    except (KeyError, ValueError, TypeError):
        raise ApiError("Unexpected exchange rate data")