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

from config import CORS_ORIGINS, DEBUG
from database import get_db
from models import init_db
from routers import auth_routes, chat, games, npcs, public

app = FastAPI(
    title="Tchoff API",
    description="NPC dialogue for games — powered by Grok. tchoff.com",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(auth_routes.router, prefix="/api")
app.include_router(games.router, prefix="/api")
app.include_router(npcs.router, prefix="/api")
app.include_router(public.router, prefix="/api")
app.include_router(chat.router, prefix="/api")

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
