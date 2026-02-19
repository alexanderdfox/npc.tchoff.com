"""
Production API for NPC dialogue. FastAPI + SQLite + Grok.
"""

import os
from pathlib import Path

# Load .env if available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from config import CORS_ORIGINS, DEBUG, JWT_SECRET_INSECURE
from database import get_db
from models import init_db
from routers import auth_routes, chat, games, npcs, public

app = FastAPI(
    title="Tchoff API",
    description="NPC dialogue for games — powered by Grok. tchoff.com",
    version="1.0.0",
)

# Security headers
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if not DEBUG:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

app.add_middleware(SecurityHeadersMiddleware)

# CORS: "*" + credentials is insecure; use explicit origins in production
_cors_wildcard = not CORS_ORIGINS or (len(CORS_ORIGINS) == 1 and CORS_ORIGINS[0] == "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS else ["*"],
    allow_credentials=not _cors_wildcard,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(auth_routes.router, prefix="/api")
app.include_router(games.router, prefix="/api")
app.include_router(npcs.router, prefix="/api")
app.include_router(public.router, prefix="/api")
app.include_router(chat.router, prefix="/api")


@app.on_event("startup")
def startup():
    if not DEBUG and JWT_SECRET_INSECURE:
        raise RuntimeError(
            "SECURITY: Set JWT_SECRET (min 32 chars) in production. "
            "Generate with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
        )


# API root
@app.get("/api")
def api_root():
    return {"message": "Tchoff API", "site": "tchoff.com", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


# Static frontend - mount last so / serves index.html
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


def _ensure_data_dir():
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(exist_ok=True)


if __name__ == "__main__":
    import uvicorn
    _ensure_data_dir()
    init_db()
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=DEBUG,
    )
