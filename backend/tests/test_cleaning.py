from datetime import datetime, timezone

from schemas.market import PricePoint
from services.cleaning import clean_history


def point(day, price):
    return PricePoint(timestamp=datetime(2026, 1, day, tzinfo=timezone.utc),
                      price_usd=price, market_cap_usd=1, volume_usd=1)


def test_duplicates_removed_and_gaps_reported():
    df, issues = clean_history([point(1, 100), point(1, 100), point(3, 101)])
    assert len(df) == 2
    assert {"duplicate", "missing_data"} <= {kind for kind, _ in issues}


def test_outlier_is_flagged_but_kept():
    prices = [100, 101, 102, 103, 160, 161]
    df, issues = clean_history([point(d, p) for d, p in enumerate(prices, 1)])
    assert len(df) == 6
    assert [kind for kind, _ in issues] == ["outlier"]