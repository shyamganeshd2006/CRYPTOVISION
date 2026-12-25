import pandas as pd

from analytics.insights import build_insights
from schemas.market import CoinMarket


def table(values):
    index = pd.date_range("2026-01-01", periods=len(values))
    return pd.DataFrame({"a": values}, index=index)


COIN = CoinMarket.model_validate({
    "id": "a", "symbol": "a", "name": "A", "current_price": 50,
    "last_updated": "2026-01-31T00:00:00Z"})


def test_drawdown_and_volume_spike_found():
    items = build_insights([COIN], table([100.0] * 30 + [50.0]), table([10.0] * 30 + [40.0]))
    titles = {item["title"] for item in items}
    assert {"Large drawdown: A", "Unusual volume: A"} <= titles


def test_nothing_invented_without_history():
    empty = pd.DataFrame()
    assert build_insights([COIN], empty, empty) == []