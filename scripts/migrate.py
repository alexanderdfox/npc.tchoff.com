"""
One-time migration: add User model, user_id to games.
For existing DBs. Run: python -m scripts.migrate
If you have no existing data, just run scripts.seed - it creates everything.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from database import get_engine
from models import Base


def migrate():
    engine = get_engine()

    with engine.connect() as conn:
        try:
            conn.execute(text("SELECT 1 FROM users LIMIT 1"))
            conn.commit()
            print("Migration already applied.")
            return
        except Exception:
            conn.rollback()

    print("Running migration...")
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE IF NOT EXISTS users (id CHAR(36) PRIMARY KEY, email VARCHAR(255) UNIQUE NOT NULL, password_hash VARCHAR(255) NOT NULL, created_at DATETIME)"))
        conn.commit()

        try:
            conn.execute(text("ALTER TABLE api_keys ADD COLUMN user_id CHAR(36)"))
            conn.commit()
        except Exception as e:
            if "duplicate" not in str(e).lower():
                print(f"api_keys: {e}")
            conn.rollback()

        try:
            conn.execute(text("ALTER TABLE games ADD COLUMN user_id CHAR(36)"))
            conn.commit()
        except Exception as e:
            if "duplicate" not in str(e).lower():
                print(f"games: {e}")
            conn.rollback()

    import bcrypt
    from database import get_db
    from models import User, APIKey, Game

    with get_db() as db:
        demo = db.query(User).filter(User.email == "demo@tchoff.com").first()
        if not demo:
            demo = User(
                email="demo@tchoff.com",
                password_hash=bcrypt.hashpw(b"demo123", bcrypt.gensalt()).decode(),
            )
            db.add(demo)
            db.flush()
            db.refresh(demo)
            print("  Created demo user: demo@tchoff.com / demo123")

        for ak in db.query(APIKey).filter(APIKey.user_id == None).all():
            ak.user_id = demo.id

        for game in db.query(Game).all():
            if not game.user_id:
                game.user_id = demo.id
                print(f"  Migrated game: {game.name}")

    print("Migration complete.")


if __name__ == "__main__":
    migrate()
