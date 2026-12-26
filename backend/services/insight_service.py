from sqlalchemy import func, select

from analytics.insights import build_insights
from analytics.statistics import price_table
from database.connection import SessionLocal
from models.tables import DataQualityLog, HistoricalPrice
from services.market_service import get_market


def get_insights():
    market = get_market()
    with SessionLocal() as session:
        rows = session.execute(select(
            HistoricalPrice.coin_id, HistoricalPrice.price_date,
            HistoricalPrice.price_usd, HistoricalPrice.volume_usd)).all()
        quality = session.execute(
            select(DataQualityLog.coin_id, DataQualityLog.issue_type, func.count())
            .group_by(DataQualityLog.coin_id, DataQualityLog.issue_type)
            .order_by(DataQualityLog.coin_id)).all()
    if not rows:
        raise LookupError("No history yet. Run the collector with --backfill.")

    prices = price_table([(r.coin_id, r.price_date, r.price_usd) for r in rows])
    volumes = price_table([(r.coin_id, r.price_date, r.volume_usd) for r in rows])
    return {
        "history_as_of": prices.index[-1].date().isoformat(),
        "market_fetched_at": market.fetched_at,
        "is_stale": market.is_stale,
        "insights": build_insights(market.coins, prices, volumes),
        "quality": [{"coin_id": c, "issue_type": t, "count": n} for c, t, n in quality],
    }
def list_quality(page, page_size):
    with SessionLocal() as session:
        total = session.scalar(select(func.count()).select_from(DataQualityLog))
        rows = session.scalars(
            select(DataQualityLog).order_by(DataQualityLog.log_id.desc())
            .offset((page - 1) * page_size).limit(page_size)).all()
    return {"total": total, "page": page, "page_size": page_size,
            "items": [{"id": r.log_id, "coin_id": r.coin_id,
                       "issue_type": r.issue_type, "details": r.details} for r in rows]}