"""
Auth routes: register, login, me. Rate limited.
"""

from fastapi import APIRouter, Depends, HTTPException, Request

from auth import create_token, get_current_user, hash_password, verify_password
from database import get_db
from models import User
from rate_limit import check_auth_rate
from schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/register")
def register(data: RegisterRequest, request: Request):
    """Create a new user account. Rate limited."""
    check_auth_rate(_client_ip(request))
    with get_db() as db:
        existing = db.query(User).filter(User.email == data.email).first()
        if existing:
            raise HTTPException(status_code=409, detail="An account with this email already exists")
        user = User(
            email=data.email,
            password_hash=hash_password(data.password),
        )
        db.add(user)
        db.flush()
        db.refresh(user)
        token = create_token(user.id)
        return {"token": token, "user": {"id": user.id, "email": user.email}}


@router.post("/login")
def login(data: LoginRequest, request: Request):
    """Log in and get a JWT token. Rate limited."""
    check_auth_rate(_client_ip(request))
    with get_db() as db:
        user = db.query(User).filter(User.email == data.email).first()
        if not user or not verify_password(data.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        token = create_token(user.id)
        return {"token": token, "user": {"id": user.id, "email": user.email}}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    """Get the authenticated user."""
    return {"id": user.id, "email": user.email}
