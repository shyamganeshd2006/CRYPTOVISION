from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import sessionmaker

from database.connection import engine
from schemas.portfolio import TransactionIn
from services import auth_service, portfolio_service


def test_users_cannot_touch_each_others_purchases(monkeypatch):
    with engine.connect() as conn:
        outer = conn.begin()
        factory = sessionmaker(bind=conn, join_transaction_mode="create_savepoint")
        monkeypatch.setattr(portfolio_service, "SessionLocal", factory)
        monkeypatch.setattr(auth_service, "SessionLocal", factory)
        conn.execute(text("INSERT INTO cryptocurrencies (coin_id, symbol, name) "
                          "VALUES ('test-coin', 'tst', 'Test')"))
        alice = auth_service.register("alice@test.dev", "password-1")
        bob = auth_service.register("bob@test.dev", "password-2")
        data = TransactionIn(coin_id="test-coin", quantity=1, purchase_price=10,
                             currency="USD", purchase_date=date(2026, 1, 1))

        new_id = portfolio_service.add_transaction(data, alice)["transaction_id"]
        assert not portfolio_service.delete_transaction(new_id, bob)
        assert portfolio_service.delete_transaction(new_id, alice)
        outer.rollback()