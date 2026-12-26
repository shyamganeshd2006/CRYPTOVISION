from datetime import date, datetime

from sqlalchemy import DateTime, Numeric, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True), float: Numeric()}


class Cryptocurrency(Base):
    __tablename__ = "cryptocurrencies"
    coin_id: Mapped[str] = mapped_column(primary_key=True)
    symbol: Mapped[str]
    name: Mapped[str]
    image_url: Mapped[str | None]


class ExchangeRateRow(Base):
    __tablename__ = "exchange_rates"
    rate_date: Mapped[date] = mapped_column(primary_key=True)
    base_currency: Mapped[str] = mapped_column(primary_key=True)
    quote_currency: Mapped[str] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(primary_key=True)
    rate: Mapped[float]


class MarketSnapshot(Base):
    __tablename__ = "market_snapshots"
    snapshot_id: Mapped[int] = mapped_column(primary_key=True)
    coin_id: Mapped[str]
    price_usd: Mapped[float]
    price_inr: Mapped[float | None]
    inr_is_converted: Mapped[bool]
    usd_inr_rate: Mapped[float | None]
    rate_date: Mapped[date | None]
    market_cap_usd: Mapped[float | None]
    volume_usd: Mapped[float | None]
    change_24h_pct: Mapped[float | None]
    change_7d_pct: Mapped[float | None]
    market_cap_rank: Mapped[int | None]
    source_updated_at: Mapped[datetime]


class HistoricalPrice(Base):
    __tablename__ = "historical_prices"
    coin_id: Mapped[str] = mapped_column(primary_key=True)
    price_date: Mapped[date] = mapped_column(primary_key=True)
    price_usd: Mapped[float]
    market_cap_usd: Mapped[float | None]
    volume_usd: Mapped[float | None]
    fetched_at: Mapped[datetime] = mapped_column(server_default=func.now())


class DataQualityLog(Base):
    __tablename__ = "data_quality_logs"
    log_id: Mapped[int] = mapped_column(primary_key=True)
    coin_id: Mapped[str | None]
    issue_type: Mapped[str]
    details: Mapped[str]
class User(Base):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str]
    password_hash: Mapped[str | None]


class Portfolio(Base):
    __tablename__ = "portfolio"
    portfolio_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]
    name: Mapped[str]


class PortfolioTransaction(Base):
    __tablename__ = "portfolio_transactions"
    transaction_id: Mapped[int] = mapped_column(primary_key=True)
    portfolio_id: Mapped[int]
    coin_id: Mapped[str]
    quantity: Mapped[float]
    purchase_price: Mapped[float]
    currency: Mapped[str]
    fee: Mapped[float]
    purchase_date: Mapped[date]    