"""
Production configuration. All settings via environment variables.
"""

import os

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{os.path.join(os.path.dirname(__file__), 'data', 'tchoff.db')}",
)

# Auth: API keys for game management
API_KEY_HEADER = "X-Api-Key"
API_KEY_QUERY = "api_key"  # fallback for GET requests

# xAI Grok
XAI_API_KEY = os.getenv("XAI_API_KEY")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-2-1212")
GROK_MAX_TOKENS = min(max(1, int(os.getenv("GROK_MAX_TOKENS", "256"))), 4096)
GROK_TEMPERATURE = min(max(0.0, float(os.getenv("GROK_TEMPERATURE", "0.8"))), 2.0)

# App
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")
CORS_ORIGINS_RAW = os.getenv("CORS_ORIGINS", "*").strip()
CORS_ORIGINS = [o.strip() for o in CORS_ORIGINS_RAW.split(",") if o.strip()]

# JWT - MUST set JWT_SECRET in production (min 32 chars)
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-production")
JWT_SECRET_INSECURE = len(JWT_SECRET) < 32 or JWT_SECRET == "dev-secret-change-in-production"

# Rate limiting (chat endpoint)
CHAT_RATE_LIMIT = int(os.getenv("CHAT_RATE_LIMIT", "30"))
CHAT_RATE_WINDOW = int(os.getenv("CHAT_RATE_WINDOW", "60"))
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24 * 7  # 7 days
