import pandas as pd
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from models.tables import (Cryptocurrency, DataQualityLog, ExchangeRateRow,
                           HistoricalPrice, MarketSnapshot)


def _optional(value):
    return None if pd.isna(value) else float(value)


def save_market(session, market):
    for coin in market.coins:
        values = {"coin_id": coin.coin_id, "symbol": coin.symbol,
                  "name": coin.name, "image_url": coin.image_url}
        session.execute(insert(Cryptocurrency).values(values)
                        .on_conflict_do_update(index_elements=["coin_id"], set_=values))

    if market.usd_inr_rate:
        session.execute(insert(ExchangeRateRow).values(
            rate_date=market.rate_date, base_currency="USD", quote_currency="INR",
            source="frankfurter", rate=market.usd_inr_rate,
        ).on_conflict_do_nothing())

    for coin in market.coins:
        row = coin.model_dump(exclude={"symbol", "name", "image_url"})
        row.update(usd_inr_rate=market.usd_inr_rate, rate_date=market.rate_date,
                   inr_is_converted=coin.price_inr is not None)
        session.execute(insert(MarketSnapshot).values(row)
                        .on_conflict_do_nothing(
                            index_elements=["coin_id", "source_updated_at"]))


def save_history(session, coin_id, df):
    if df.empty:
        return
    rows = [{"coin_id": coin_id, "price_date": r.price_date,
             "price_usd": float(r.price_usd),
             "market_cap_usd": _optional(r.market_cap_usd),
             "volume_usd": _optional(r.volume_usd)}
            for r in df.itertuples()]
    statement = insert(HistoricalPrice).values(rows)
    session.execute(statement.on_conflict_do_update(
        index_elements=["coin_id", "price_date"],
        set_={c: statement.excluded[c]
              for c in ("price_usd", "market_cap_usd", "volume_usd")}))


def log_issues(session, coin_id, issues):
    for issue_type, details in issues:
        exists = session.scalar(select(DataQualityLog.log_id).where(
            DataQualityLog.coin_id == coin_id,
            DataQualityLog.issue_type == issue_type,
            DataQualityLog.details == details).limit(1))
        if not exists:
            session.add(DataQualityLog(
                coin_id=coin_id, issue_type=issue_type, details=details))