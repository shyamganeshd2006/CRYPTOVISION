from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class TransactionIn(BaseModel):
    coin_id: str = Field(pattern="^[a-z0-9-]+$", max_length=100)
    quantity: float = Field(gt=0, lt=1e12)
    purchase_price: float = Field(gt=0, lt=1e12)
    currency: Literal["USD", "INR"]
    fee: float = Field(0, ge=0, lt=1e12)
    purchase_date: date

    @field_validator("purchase_date")
    @classmethod
    def check_date(cls, value):
        if not date(2009, 1, 3) <= value <= date.today():
            raise ValueError("Purchase date must be between 2009 and today")
        return value