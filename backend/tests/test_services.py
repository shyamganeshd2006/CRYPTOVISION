import httpx
import pytest

from services.cache import TTLCache
from services.http_client import ApiError, get_json


def fake_client(*statuses):
    replies = iter(statuses)
    return httpx.Client(transport=httpx.MockTransport(
        lambda request: httpx.Response(next(replies), json={"ok": True})))


def test_retries_after_rate_limit():
    result = get_json("https://x.test", client=fake_client(429, 200),
                      sleep=lambda s: None)
    assert result == {"ok": True}


def test_bad_key_is_not_retried():
    with pytest.raises(ApiError) as error:
        get_json("https://x.test", client=fake_client(401))
    assert error.value.status_code == 401


def test_stale_data_used_when_api_fails():
    cache = TTLCache()
    cache.get_or_fetch("k", 0, lambda: "old")

    def fail():
        raise ApiError("down")

    value, _, stale = cache.get_or_fetch("k", 0, fail)
    assert value == "old" and stale


def test_invalid_price_rejected():
    from schemas.market import PricePoint
    with pytest.raises(ValueError):
        PricePoint(timestamp=0, price_usd=-5)