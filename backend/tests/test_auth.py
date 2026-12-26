from fastapi.testclient import TestClient
from pydantic import SecretStr

from config import settings
from main import app
from services import auth_service

client = TestClient(app)


def test_token_works_and_tampering_fails(monkeypatch):
    monkeypatch.setattr(settings, "secret_key", SecretStr("x" * 40))
    token = auth_service.create_token(7)
    assert auth_service.read_token(token) == 7
    assert auth_service.read_token(token + "bad") is None


def test_portfolio_needs_login():
    assert client.get("/api/portfolio").status_code == 401


def test_short_password_rejected():
    response = client.post("/api/auth/register",
                           json={"email": "a@b.com", "password": "123"})
    assert response.status_code == 422