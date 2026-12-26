from sqlalchemy.orm import sessionmaker

from database.connection import engine
from services import auth_service


def test_reset_link_works_only_once(monkeypatch):
    with engine.connect() as conn:
        outer = conn.begin()
        factory = sessionmaker(bind=conn, join_transaction_mode="create_savepoint")
        monkeypatch.setattr(auth_service, "SessionLocal", factory)
        auth_service.register("reset@test.dev", "old-password")
        token = auth_service.create_reset_token("reset@test.dev")

        assert auth_service.read_token(token) is None  # not a login token
        assert auth_service.reset_password(token, "new-password")
        assert not auth_service.reset_password(token, "other-password")
        assert auth_service.authenticate("reset@test.dev", "new-password")
        assert not auth_service.authenticate("reset@test.dev", "old-password")
        outer.rollback()