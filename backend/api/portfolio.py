from typing import Literal

from fastapi import APIRouter, Depends, HTTPException

from api.auth import current_user
from schemas.portfolio import TransactionIn
from services import portfolio_service as service
from services.http_client import ApiError

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


@router.get("")
def portfolio(currency: Literal["USD", "INR"] = "INR",
              user_id: int = Depends(current_user)):
    try:
        return service.get_portfolio(currency, user_id)
    except ApiError as exc:
        raise HTTPException(503, f"Data provider unavailable: {exc}")
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@router.get("/coins")  # public: also used by Historical Charts
def coins():
    return service.list_coins()


@router.post("/transactions", status_code=201)
def add(data: TransactionIn, user_id: int = Depends(current_user)):
    try:
        return service.add_transaction(data, user_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))


@router.delete("/transactions/{transaction_id}", status_code=204)
def remove(transaction_id: int, user_id: int = Depends(current_user)):
    if not service.delete_transaction(transaction_id, user_id):
        raise HTTPException(404, "Transaction not found")