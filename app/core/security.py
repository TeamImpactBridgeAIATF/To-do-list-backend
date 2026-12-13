from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings


# ── Password hashing (bcrypt directly — no passlib) ──────────────────────────

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ── JWT ───────────────────────────────────────────────────────────────────────

def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    # iat (issued-at) enables session invalidation when password changes
    to_encode.update({"exp": expire, "iat": now, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict[str, Any]) -> str:
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "iat": now, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


def decode_refresh_token(token: str) -> dict[str, Any]:
    """
    Decode and validate a refresh token.
    Raises jose.JWTError if the token is invalid, expired, or not typed as 'refresh'.
    This prevents an access token from being accepted where a refresh token is required.
    """
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    if payload.get("type") != "refresh":
        raise JWTError("Token is not a refresh token")
    return payload


def token_issued_before_password_change(
    payload: dict[str, Any],
    password_changed_at: datetime | None,
) -> bool:
    """
    True when a token predates the user's last password change, meaning the
    session should be considered revoked. Used for both access and refresh
    tokens so a stale refresh token cannot mint a fresh access token.

    Tolerate naive datetimes coming back from SQLite by treating them as UTC.
    """
    issued_at = payload.get("iat")
    if not issued_at or not password_changed_at:
        return False

    token_issued = datetime.fromtimestamp(issued_at, tz=timezone.utc)
    changed_at = password_changed_at
    if changed_at.tzinfo is None:
        changed_at = changed_at.replace(tzinfo=timezone.utc)

    # JWT iat is second-granular. Compare at the same granularity so a token
    # minted in the same second as a password change/logout is never locked out.
    return int(token_issued.timestamp()) < int(changed_at.timestamp())
