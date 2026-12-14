"""Password hashing and JWT helpers (python-jose)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.core.config import Settings, get_settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def _utcnow() -> datetime:
    return datetime.now(UTC)


def create_access_token(
    *,
    user_id: int,
    role: str,
    school_id: int | None = None,
    settings: Settings | None = None,
) -> str:
    settings = settings or get_settings()
    now = _utcnow()
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "user_id": user_id,
        "role": role,
        "type": "access",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    if school_id is not None and role != "parent":
        payload["school_id"] = school_id
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token(*, user_id: int, settings: Settings | None = None) -> str:
    settings = settings or get_settings()
    now = _utcnow()
    payload = {
        "sub": str(user_id),
        "user_id": user_id,
        "type": "refresh",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "exp": now + timedelta(days=settings.refresh_token_days),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str, *, settings: Settings | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    return jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
        audience=settings.jwt_audience,
        issuer=settings.jwt_issuer,
        options={"require_exp": True, "require_iat": True},
    )


class TokenError(Exception):
    pass


def parse_access_token(token: str, *, settings: Settings | None = None) -> dict[str, Any]:
    try:
        payload = decode_token(token, settings=settings)
    except JWTError as exc:
        raise TokenError("invalid token") from exc
    if payload.get("type") != "access":
        raise TokenError("not an access token")
    return payload


def parse_refresh_token(token: str, *, settings: Settings | None = None) -> dict[str, Any]:
    try:
        payload = decode_token(token, settings=settings)
    except JWTError as exc:
        raise TokenError("invalid token") from exc
    if payload.get("type") != "refresh":
        raise TokenError("not a refresh token")
    return payload
