from datetime import date, datetime

from pydantic import BaseModel, Field


class CoinMarket(BaseModel):
    coin_id: str = Field(validation_alias="id")
    symbol: str
    name: str
    image_url: str | None = Field(None, validation_alias="image")
    price_usd: float = Field(validation_alias="current_price", gt=0)
    price_inr: float | None = None
    market_cap_usd: float | None = Field(None, validation_alias="market_cap", ge=0)
    volume_usd: float | None = Field(None, validation_alias="total_volume", ge=0)
    market_cap_rank: int | None = None
    change_24h_pct: float | None = Field(
        None, validation_alias="price_change_percentage_24h_in_currency")
    change_7d_pct: float | None = Field(
        None, validation_alias="price_change_percentage_7d_in_currency")
    source_updated_at: datetime = Field(validation_alias="last_updated")


class ExchangeRate(BaseModel):
    rate: float = Field(gt=0)
    rate_date: date


class MarketResponse(BaseModel):
    coins: list[CoinMarket]
    usd_inr_rate: float | None
    rate_date: date | None
    inr_is_converted: bool = True
    fetched_at: datetime
    is_stale: bool


class PricePoint(BaseModel):
    timestamp: datetime
    price_usd: float = Field(gt=0)
    market_cap_usd: float | None = Field(None, ge=0)
    volume_usd: float | None = Field(None, ge=0)


class Candle(BaseModel):
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)