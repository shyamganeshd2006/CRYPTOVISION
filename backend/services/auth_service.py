import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from config import settings
from database.connection import SessionLocal
from models.tables import Portfolio, User

hasher = PasswordHash.recommended()
DUMMY_HASH = hasher.hash("not-a-real-password")
_failures = defaultdict(list)


def _secret():
    key = settings.secret_key.get_secret_value()
    if len(key) < 32:
        raise RuntimeError("Set SECRET_KEY (32+ characters) in .env")
    return key


def create_token(user_id):
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.token_minutes)
    return jwt.encode({"sub": str(user_id), "exp": expires}, _secret(), algorithm="HS256")


def read_token(token):
    try:
        return int(jwt.decode(token, _secret(), algorithms=["HS256"])["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None


def register(email, password):
    try:
        with SessionLocal.begin() as session:
            user = User(email=email, password_hash=hasher.hash(password))
            session.add(user)
            session.flush()
            session.add(Portfolio(user_id=user.user_id, name="My Portfolio"))
            return user.user_id
    except IntegrityError:
        raise ValueError("Email already registered")


def authenticate(email, password):
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        stored = user.password_hash if user else None
        valid = hasher.verify(password, stored or DUMMY_HASH)
        return user.user_id if stored and valid else None


def user_exists(user_id):
    with SessionLocal() as session:
        return session.get(User, user_id) is not None


def too_many_failures(key):
    _failures[key] = [t for t in _failures[key] if time.monotonic() - t < 300]
    return len(_failures[key]) >= 5


def record_failure(key):
    _failures[key].append(time.monotonic())
def create_reset_token(email):
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        if not user or not user.password_hash:
            return None
        expires = datetime.now(timezone.utc) + timedelta(minutes=15)
        return jwt.encode({"sub": str(user.user_id), "exp": expires},
                          _secret() + user.password_hash, algorithm="HS256")


def reset_password(token, new_password):
    try:
        user_id = int(jwt.decode(token, options={"verify_signature": False})["sub"])
        with SessionLocal.begin() as session:
            user = session.get(User, user_id, with_for_update=True)
            if not user or not user.password_hash:
                return False
            jwt.decode(token, _secret() + user.password_hash, algorithms=["HS256"])
            user.password_hash = hasher.hash(new_password)
            for key in [k for k in _failures if k[0] == user.email]:
                del _failures[key]
        return True
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return False    