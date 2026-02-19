"""
Simple in-memory rate limiting. Use Redis for multi-instance deployments.
"""

from collections import defaultdict
from time import time

from fastapi import HTTPException

from config import CHAT_RATE_LIMIT, CHAT_RATE_WINDOW

_chat_timestamps: dict[str, list[float]] = defaultdict(list)
_auth_timestamps: dict[str, list[float]] = defaultdict(list)

AUTH_RATE_LIMIT = 10
AUTH_RATE_WINDOW = 300  # 5 min


def check_chat_rate(identifier: str) -> None:
    """Raise if over rate limit. Call with IP or user id."""
    now = time()
    cutoff = now - CHAT_RATE_WINDOW
    timestamps = _chat_timestamps[identifier]
    timestamps[:] = [t for t in timestamps if t > cutoff]
    if len(timestamps) >= CHAT_RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Try again later.",
            headers={"Retry-After": str(CHAT_RATE_WINDOW)},
        )
    timestamps.append(now)


def check_auth_rate(identifier: str) -> None:
    """Rate limit login/register. 10 attempts per 5 min per IP."""
    now = time()
    cutoff = now - AUTH_RATE_WINDOW
    timestamps = _auth_timestamps[identifier]
    timestamps[:] = [t for t in timestamps if t > cutoff]
    if len(timestamps) >= AUTH_RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many login attempts. Try again in a few minutes.",
            headers={"Retry-After": str(AUTH_RATE_WINDOW)},
        )
    timestamps.append(now)
