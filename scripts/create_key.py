"""
Create a new API key for a user.
Run: python -m scripts.create_key "Key name" user@example.com

The user must exist (sign up via the web UI or create manually).
"""

import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from auth import hash_key
from database import get_db
from models import APIKey, User, init_db


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "API Key"
    email = sys.argv[2] if len(sys.argv) > 2 else "demo@tchoff.com"
    raw_key = f"tchoff_{secrets.token_urlsafe(32)}"

    (Path(__file__).parent.parent / "data").mkdir(exist_ok=True)
    init_db()

    with get_db() as db:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            print(f"User {email} not found. Sign up via the web UI first.")
            sys.exit(1)
        ak = APIKey(name=name, key_hash=hash_key(raw_key), user_id=user.id)
        db.add(ak)
        db.flush()
        print(f"Created API key for {email}")
        print(f"\nRaw key (save this - it won't be shown again):\n  {raw_key}\n")
        print("Use in requests: X-Api-Key: <key>")


if __name__ == "__main__":
    main()
