from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from services import auth_service
from config import settings
from services.email_service import send_reset_email

router = APIRouter(prefix="/api/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


class Credentials(BaseModel):
    email: str = Field(max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    user_id = auth_service.read_token(credentials.credentials) if credentials else None
    if not user_id or not auth_service.user_exists(user_id):
        raise HTTPException(401, "Please log in", headers={"WWW-Authenticate": "Bearer"})
    return user_id


def _session(user_id, email):
    return {"access_token": auth_service.create_token(user_id), "email": email}


@router.post("/register", status_code=201)
def register(data: Credentials):
    email = data.email.lower()
    try:
        return _session(auth_service.register(email, data.password), email)
    except ValueError as exc:
        raise HTTPException(409, str(exc))


@router.post("/login")
def login(data: Credentials, request: Request):
    email = data.email.lower()
    key = (email, request.client.host if request.client else "")
    if auth_service.too_many_failures(key):
        raise HTTPException(429, "Too many attempts. Try again in 5 minutes.")
    user_id = auth_service.authenticate(email, data.password)
    if not user_id:
        auth_service.record_failure(key)
        raise HTTPException(401, "Wrong email or password")
    return _session(user_id, email)
class ForgotRequest(BaseModel):
    email: str = Field(max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ResetRequest(BaseModel):
    token: str = Field(max_length=1000)
    password: str = Field(min_length=8, max_length=128)


@router.post("/forgot-password")
def forgot_password(data: ForgotRequest, background: BackgroundTasks):
    email = data.email.lower()
    key = (email, "reset")
    if not auth_service.too_many_failures(key):  # max 5 emails per 5 minutes
        auth_service.record_failure(key)
        token = auth_service.create_reset_token(email)
        if token:
            link = f"{settings.frontend_origin}/reset-password#token={token}"
            background.add_task(send_reset_email, email, link)
    # same reply either way, so nobody can check which emails exist
    return {"message": "If that email is registered, a reset link has been sent."}


@router.post("/reset-password")
def reset_password(data: ResetRequest):
    if not auth_service.reset_password(data.token, data.password):
        raise HTTPException(400, "This link is invalid or has expired")
    return {"message": "Password changed. You can log in now."}