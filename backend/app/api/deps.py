"""Shared FastAPI dependencies: database session, current user, roles, services."""
from __future__ import annotations

from collections.abc import Iterator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request, status
from redis import Redis
from sqlalchemy.orm import Session

from ..core.config import Settings, get_settings
from ..core.security import decode_access_token
from ..db.models import User
from ..services.ward_service import WardService


def get_db(request: Request) -> Iterator[Session]:
    db = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def get_ward(request: Request) -> WardService:
    return request.app.state.ward


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


DB = Annotated[Session, Depends(get_db)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
WardDep = Annotated[WardService, Depends(get_ward)]
RedisDep = Annotated[Redis, Depends(get_redis)]


def get_current_user(request: Request, db: DB, settings: SettingsDep) -> User:
    token = request.cookies.get(settings.cookie_name)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please sign in.")
    try:
        claims = decode_access_token(token, settings)
    except jwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Your session has expired. Please sign in again.") from exc
    user = db.get(User, int(claims["sub"]))
    if user is None or user.role != claims["role"]:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Your session is no longer valid.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: str):
    def dependency(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not have access to this resource.")
        return user
    return dependency


PatientUser = Annotated[User, Depends(require_role("patient"))]
ClinicianUser = Annotated[User, Depends(require_role("clinician"))]
