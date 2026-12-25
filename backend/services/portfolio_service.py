from sqlalchemy import delete, select

from analytics.portfolio import convert, daily_values, rate_on, summarise
from database.connection import SessionLocal
from models.tables import (Cryptocurrency, HistoricalPrice, Portfolio,
                           PortfolioTransaction, User)
from services.fx_history import get_usd_inr_series
from services.http_client import ApiError
from services.market_service import get_market

LOCAL_EMAIL = "local@cryptovision.dev"  # until login is added


def _portfolio_id(session):
    return session.scalar(
        select(Portfolio.portfolio_id)
        .join(User, User.user_id == Portfolio.user_id)
        .where(User.email == LOCAL_EMAIL, Portfolio.name == "My Portfolio"))


def list_coins():
    with SessionLocal() as session:
        coins = session.scalars(select(Cryptocurrency).order_by(Cryptocurrency.name))
        return [{"coin_id": c.coin_id, "name": c.name} for c in coins]


def add_transaction(data):
    with SessionLocal.begin() as session:
        if not session.get(Cryptocurrency, data.coin_id):
            raise LookupError("Unknown coin")
        row = PortfolioTransaction(portfolio_id=_portfolio_id(session), **data.model_dump())
        session.add(row)
        session.flush()
        return {"transaction_id": row.transaction_id}


def delete_transaction(transaction_id):
    with SessionLocal.begin() as session:
        result = session.execute(delete(PortfolioTransaction).where(
            PortfolioTransaction.transaction_id == transaction_id,
            PortfolioTransaction.portfolio_id == _portfolio_id(session)))
        return result.rowcount > 0


def get_portfolio(currency):
    with SessionLocal() as session:
        rows = session.execute(
            select(PortfolioTransaction, Cryptocurrency.name)
            .join(Cryptocurrency, Cryptocurrency.coin_id == PortfolioTransaction.coin_id)
            .where(PortfolioTransaction.portfolio_id == _portfolio_id(session))
            .order_by(PortfolioTransaction.purchase_date)).all()
        transactions = [{
            "transaction_id": t.transaction_id, "coin_id": t.coin_id, "name": name,
            "quantity": float(t.quantity), "purchase_price": float(t.purchase_price),
            "currency": t.currency, "fee": float(t.fee), "purchase_date": t.purchase_date,
        } for t, name in rows]
        if not transactions:
            return {"currency": currency, "transactions": [], "holdings": [], "history": []}

        ids = {t["coin_id"] for t in transactions}
        price_rows = session.execute(
            select(HistoricalPrice.coin_id, HistoricalPrice.price_date,
                   HistoricalPrice.price_usd)
            .where(HistoricalPrice.coin_id.in_(ids),
                   HistoricalPrice.price_date >= transactions[0]["purchase_date"])
            .order_by(HistoricalPrice.price_date)).all()
        latest = session.execute(
            select(HistoricalPrice.coin_id, HistoricalPrice.price_usd)
            .where(HistoricalPrice.coin_id.in_(ids))
            .order_by(HistoricalPrice.price_date)).all()

    prices = {coin_id: float(price) for coin_id, price in latest}  # newest wins
    live = {}
    try:
        market = get_market()
        if not market.is_stale:
            live = {c.coin_id: c.price_usd for c in market.coins}
    except ApiError:
        pass
    prices.update(live)

    rates, current_rate = None, None
    if currency == "INR" or any(t["currency"] == "INR" for t in transactions):
        rates = get_usd_inr_series(transactions[0]["purchase_date"])
        current_rate = float(rates.iloc[-1])

    for t in transactions:
        amount = t["quantity"] * t["purchase_price"] + t["fee"]
        rate = None if t["currency"] == currency else rate_on(rates, t["purchase_date"])
        t["cost"] = convert(amount, t["currency"], currency, rate)

    shown = {coin: convert(p, "USD", currency, current_rate) for coin, p in prices.items()}
    return {
        **summarise(transactions, shown),
        "currency": currency,
        "transactions": transactions,
        "history": daily_values(transactions, price_rows, currency, rates),
        "uses_stored_prices": not ids <= live.keys(),
    }