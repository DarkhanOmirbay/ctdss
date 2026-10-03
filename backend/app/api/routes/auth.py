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
    username = body.username.strip().lower()
    client = request.client.host if request.client else "unknown"
    # Only failures count. The per-account limit holds even when the client address changes or is shared
    # (behind the web proxy every browser can arrive from the same address).
    limits = ((f"login:account:{username}", settings.login_failures_per_account),
              (f"login:client:{client}", settings.login_failures_per_client))
    if any(rate_limit.exceeded(redis, bucket, limit) for bucket, limit in limits):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Too many failed sign-in attempts. Try again in a few minutes.")
    user = db.scalar(select(User).where(User.username == username))
    valid = verify_password(body.password, user.password_hash if user else _DUMMY_HASH)
    if user is None or not valid:
        for bucket, _ in limits:
            rate_limit.hit(redis, bucket, settings.login_window_seconds)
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
