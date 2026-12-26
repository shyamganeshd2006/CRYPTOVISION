import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from api.auth import current_user
from main import app
from services import analytics_service, market_service
from services.http_client import ApiError

client = TestClient(app)


def raiser(error):
    def fail(*args):
        raise error
    return fail


def test_provider_down_gives_503(monkeypatch):
    monkeypatch.setattr(market_service, "get_market", raiser(ApiError("down")))
    assert client.get("/api/market").status_code == 503


def test_database_down_gives_503(monkeypatch):
    error = OperationalError("query", {}, Exception())
    monkeypatch.setattr(analytics_service, "summary", raiser(error))
    assert client.get("/api/analytics/summary").status_code == 503


@pytest.mark.parametrize("url", [
    "/api/coins/bitcoin/history?days=5",
    "/api/compare?ids=a,b,c,d,e,f",
])
def test_bad_query_rejected(url):
    assert client.get(url).status_code == 422


def test_negative_quantity_rejected():
    app.dependency_overrides[current_user] = lambda: 1
    try:
        response = client.post("/api/portfolio/transactions", json={
            "coin_id": "bitcoin", "quantity": -1, "purchase_price": 1,
            "currency": "USD", "purchase_date": "2026-01-01"})
        assert response.status_code == 422
    finally:
        app.dependency_overrides.clear()