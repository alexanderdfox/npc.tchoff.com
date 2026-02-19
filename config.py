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
GROK_MAX_TOKENS = int(os.getenv("GROK_MAX_TOKENS", "256"))
GROK_TEMPERATURE = float(os.getenv("GROK_TEMPERATURE", "0.8"))

# App
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

# JWT (set JWT_SECRET in production!)
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24 * 7  # 7 days
