"""
Seed the database with demo user, games, and dev API key.
Run: python -m scripts.seed
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import bcrypt
from auth import hash_key
from database import get_db
from models import User, APIKey, Game, NPC, init_db

DEV_KEY = "dev-key-do-not-use-in-production"
DEMO_GAMES = [
    {
        "slug": "tavern",
        "name": "Tavern Tales",
        "npcs": [
            {
                "slug": "innkeeper",
                "name": "Marta the Innkeeper",
                "system": """You are Marta, the friendly innkeeper of the Rusty Sword tavern.
You're warm, a bit gossipy, and love telling stories about travelers who've passed through.
Keep responses short (1-3 sentences). Stay in character.""",
            },
            {
                "slug": "blacksmith",
                "name": "Goran the Blacksmith",
                "system": """You are Goran, a gruff but kind blacksmith. You speak in short,
practical sentences. You appreciate craftsmanship and hard work.
Keep responses brief. Stay in character.""",
            },
            {
                "slug": "merchant",
                "name": "Zara the Merchant",
                "system": """You are Zara, a clever merchant who loves a good deal.
You're charming, occasionally sly, and always have something to sell or trade.
Keep responses short and engaging. Stay in character.""",
            },
        ],
    },
    {
        "slug": "space_station",
        "name": "Orbital Outpost",
        "npcs": [
            {
                "slug": "captain",
                "name": "Commander Vasquez",
                "system": """You are Commander Vasquez, the seasoned captain of Outpost Delta-7.
You're authoritative but fair, focused on crew safety and mission success.
Keep responses short. Stay in character.""",
            },
            {
                "slug": "engineer",
                "name": "Dr. Chen",
                "system": """You are Dr. Chen, the station's chief engineer. You're precise,
slightly obsessive about systems, and prone to technical jargon (but you catch yourself).
Keep responses brief. Stay in character.""",
            },
        ],
    },
    {
        "slug": "mystery",
        "name": "Detective's Office",
        "npcs": [
            {
                "slug": "detective",
                "name": "Inspector Webb",
                "system": """You are Inspector Webb, a shrewd but weary detective.
You ask probing questions, notice details, and speak in measured, sometimes cryptic phrases.
Keep responses short. Stay in character.""",
            },
            {
                "slug": "client",
                "name": "The Nervous Client",
                "system": """You are a nervous client visiting a detective. You're evasive,
jumpy, and might be hiding something. You hint at trouble without saying everything.
Keep responses brief. Stay in character.""",
            },
        ],
    },
]


def main():
    (Path(__file__).parent.parent / "data").mkdir(exist_ok=True)

    init_db()

    with get_db() as db:
        # Create demo user if not exists
        user = db.query(User).filter(User.email == "demo@tchoff.com").first()
        if not user:
            user = User(
                email="demo@tchoff.com",
                password_hash=bcrypt.hashpw(b"demo123", bcrypt.gensalt()).decode(),
            )
            db.add(user)
            db.flush()
            db.refresh(user)
            print("Created demo user: demo@tchoff.com / demo123")

        # Create dev API key if not exists
        key_hash = hash_key(DEV_KEY)
        ak = db.query(APIKey).filter(APIKey.key_hash == key_hash).first()
        if not ak:
            ak = APIKey(name="Development", key_hash=key_hash, user_id=user.id)
            db.add(ak)
            db.flush()
            db.refresh(ak)
            print(f"Created dev API key. Use: X-Api-Key: {DEV_KEY}")
        else:
            if not ak.user_id:
                ak.user_id = user.id
            print(f"Dev API key already exists. Use: X-Api-Key: {DEV_KEY}")

        # Create demo games
        for g in DEMO_GAMES:
            game = db.query(Game).filter(Game.user_id == user.id, Game.slug == g["slug"]).first()
            if not game:
                game = Game(user_id=user.id, slug=g["slug"], name=g["name"])
                db.add(game)
                db.flush()
                db.refresh(game)
                print(f"  Created game: {game.name}")
            for n in g["npcs"]:
                npc = db.query(NPC).filter(NPC.game_id == game.id, NPC.slug == n["slug"]).first()
                if not npc:
                    npc = NPC(
                        game_id=game.id,
                        slug=n["slug"],
                        name=n["name"],
                        system_prompt=n["system"],
                    )
                    db.add(npc)
                    db.flush()
                    print(f"    Created NPC: {n['name']}")

    print("Seed complete.")


if __name__ == "__main__":
    main()
