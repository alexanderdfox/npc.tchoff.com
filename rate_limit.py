"""
Simple in-memory rate limiting. Use Redis for multi-instance deployments.
"""

from collections import defaultdict
from time import time

from config import CHAT_RATE_LIMIT, CHAT_RATE_WINDOW

_chat_timestamps: dict[str, list[float]] = defaultdict(list)


def check_chat_rate(identifier: str) -> None:
    """Raise if over rate limit. Call with IP or user id."""
    now = time()
    cutoff = now - CHAT_RATE_WINDOW
    timestamps = _chat_timestamps[identifier]
    timestamps[:] = [t for t in timestamps if t > cutoff]
    if len(timestamps) >= CHAT_RATE_LIMIT:
        from fastapi import HTTPException
        raise HTTPException(status_code=429, detail="Too many requests. Try again later.")
    timestamps.append(now)
