"""Sign-in with an httpOnly session cookie (JWT), sign-out and current user."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, Response, status
from sqlalchemy import select

from ...core.security import create_access_token, hash_password, verify_password
from ...db.models import User
from ...schemas import LoginIn, UserOut
from ...services import rate_limit
from ...services.audit import audit
from ..deps import DB, CurrentUser, RedisDep, SettingsDep

router = APIRouter(prefix="/auth", tags=["auth"])
_DUMMY_HASH = hash_password("timing-equaliser")  # compare against something when the user does not exist


@router.post("/login", response_model=UserOut)
def login(body: LoginIn, request: Request, response: Response, db: DB, settings: SettingsDep, redis: RedisDep):
    ip = request.client.host if request.client else "unknown"
    if not rate_limit.allow(redis, f"login:{ip}", settings.login_attempts_per_window, settings.login_window_seconds):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many sign-in attempts. Try again in a few minutes.")
    user = db.scalar(select(User).where(User.username == body.username.strip().lower()))
    valid = verify_password(body.password, user.password_hash if user else _DUMMY_HASH)
    if user is None or not valid:
        audit(db, request, None, "login_failed", target=body.username.strip()[:64])
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password.")
    response.set_cookie(settings.cookie_name, create_access_token(user.id, user.role, settings), httponly=True,
                        secure=settings.cookie_secure, samesite="lax", max_age=settings.session_minutes * 60, path="/")
    audit(db, request, user, "login")
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, settings: SettingsDep) -> Response:
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(settings.cookie_name, path="/", httponly=True, samesite="lax", secure=settings.cookie_secure)
    return response


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user
