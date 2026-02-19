"""
Authentication: API key (for programmatic access) and JWT (for web login).
Both resolve to a User.
"""

import hashlib
from datetime import datetime, timedelta

import bcrypt
from fastapi import Depends, HTTPException, Header, Query
from jose import JWTError, jwt

from config import JWT_ALGORITHM, JWT_EXPIRE_HOURS, JWT_SECRET
from database import get_db
from models import APIKey, User


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode() if isinstance(hashed, str) else hashed)


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def create_token(user_id: str) -> str:
    expires = datetime.utcnow() + timedelta(hours=JWT_EXPIRE_HOURS)
    payload = {"sub": user_id, "exp": expires}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None


async def get_api_key(
    x_api_key: str | None = Header(None, alias="X-Api-Key"),
    api_key: str | None = Query(None, alias="api_key"),
) -> APIKey:
    """Dependency: require valid API key."""
    key = x_api_key or api_key
    if not key:
        raise HTTPException(status_code=401, detail="Missing API key. Use X-Api-Key header or api_key query.")
    key_hash = hash_key(key)
    with get_db() as db:
        ak = db.query(APIKey).filter(APIKey.key_hash == key_hash).first()
        if not ak:
            raise HTTPException(status_code=401, detail="Invalid API key.")
        return ak


async def get_current_user(
    authorization: str | None = Header(None),
    x_api_key: str | None = Header(None, alias="X-Api-Key"),
    api_key: str | None = Query(None, alias="api_key"),
) -> User:
    """
    Dependency: require auth via JWT (Bearer) or API key.
    Returns the authenticated User.
    """
    # Try JWT first
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:].strip()
        user_id = decode_token(token)
        if user_id:
            with get_db() as db:
                user = db.query(User).filter(User.id == user_id).first()
                if user:
                    return user
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    # Fall back to API key
    key = x_api_key or api_key
    if key:
        ak = await get_api_key(x_api_key=x_api_key or key, api_key=None)
        if ak and ak.user_id:
            with get_db() as db:
                user = db.query(User).filter(User.id == ak.user_id).first()
                if user:
                    return user
        raise HTTPException(status_code=401, detail="API key has no associated user.")

    raise HTTPException(status_code=401, detail="Authentication required. Use Authorization: Bearer <token> or X-Api-Key.")
