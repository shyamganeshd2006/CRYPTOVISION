import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from database.connection import engine


def test_tables_exist():
    expected = {
        "users", "cryptocurrencies", "exchange_rates", "market_snapshots",
        "historical_prices", "portfolio", "portfolio_transactions",
        "data_quality_logs",
    }
    assert expected <= set(inspect(engine).get_table_names())


def test_negative_price_rejected():
    with engine.connect() as conn:
        transaction = conn.begin()
        conn.execute(text(
            "INSERT INTO cryptocurrencies (coin_id, symbol, name) "
            "VALUES ('test-coin', 'tst', 'Test')"
        ))
        with pytest.raises(IntegrityError):
            conn.execute(text(
                "INSERT INTO historical_prices (coin_id, price_date, price_usd) "
                "VALUES ('test-coin', CURRENT_DATE, -1)"
            ))
        transaction.rollback()  # leaves no test data behind