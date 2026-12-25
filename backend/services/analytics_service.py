from sqlalchemy import select

from analytics import statistics as stats
from database.connection import SessionLocal
from models.tables import Cryptocurrency, HistoricalPrice


def _load():
    with SessionLocal() as session:
        rows = session.execute(select(
            HistoricalPrice.coin_id, HistoricalPrice.price_date,
            HistoricalPrice.price_usd)).all()
        names = dict(session.execute(
            select(Cryptocurrency.coin_id, Cryptocurrency.name)).all())
    if not rows:
        raise LookupError("No history yet. Run the collector with --backfill.")
    return stats.price_table(rows), names


def summary(days):
    table, names = _load()
    window = table.tail(days + 1)  # N returns need N+1 prices
    usable = [c for c in table.columns if window[c].count() >= 30]
    returns_by_coin = {c: stats.performance(table[c]) for c in usable}
    return {
        "as_of": table.index[-1].date().isoformat(),
        "names": {c: names[c] for c in usable},
        "coins": [{"coin_id": c, "pegged": c in stats.PEGGED,
                   "returns": returns_by_coin[c],
                   **stats.describe(window[c], c in stats.PEGGED)} for c in usable],
        "ranking": stats.rank_performance(returns_by_coin) if usable else [],
        "correlation": stats.correlation(stats.daily_returns(window[usable])),
    }


def volatility(window):
    table, names = _load()
    rolled = stats.daily_returns(table).rolling(window).std().dropna(how="all")
    return {
        "names": {c: names[c] for c in rolled.columns},
        "series": [{"date": day.date().isoformat(),
                    **{c: stats.clean(v) for c, v in row.items()}}
                   for day, row in rolled.iterrows()],
    }