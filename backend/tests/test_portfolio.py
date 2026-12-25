from datetime import date, timedelta

import pytest

from analytics.portfolio import convert, summarise
from schemas.portfolio import TransactionIn


def test_profit_and_loss():
    rows = [{"coin_id": "a", "name": "A", "quantity": 2, "cost": 210},
            {"coin_id": "a", "name": "A", "quantity": 1, "cost": 200}]
    result = summarise(rows, {"a": 150})
    assert result["total_invested"] == 410
    assert result["total_value"] == 450
    assert result["pnl_pct"] == pytest.approx(40 / 410 * 100)


def test_currency_conversion():
    assert convert(900, "INR", "USD", 90) == 10
    assert convert(10, "USD", "INR", 90) == 900


def test_future_date_rejected():
    with pytest.raises(ValueError):
        TransactionIn(coin_id="bitcoin", quantity=1, purchase_price=1, currency="USD",
                      purchase_date=date.today() + timedelta(days=1))