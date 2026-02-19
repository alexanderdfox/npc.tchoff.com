"""
Auth routes: register, login, me.
"""

from fastapi import APIRouter, Depends, HTTPException

from auth import create_token, get_current_user, hash_password, verify_password
from database import get_db
from models import User
from schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register(data: RegisterRequest):
    """Create a new user account."""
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
def login(data: LoginRequest):
    """Log in and get a JWT token."""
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
