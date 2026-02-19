# Tchoff — NPC Dialogue for Games

[tchoff.com](https://tchoff.com) — REST API for game creators to manage games and NPCs with Grok-powered dialogue. FastAPI, SQLite/PostgreSQL, JWT + API key auth.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env   # Edit and add XAI_API_KEY (optional for chat)
python -m scripts.seed  # Demo user (demo@tchoff.com / demo123) + dev API key
DEBUG=true python main.py   # or: uvicorn main:app --reload (DEBUG skips JWT secret check)
```

Open [http://localhost:8000](http://localhost:8000) for the chat UI, [http://localhost:8000/docs](http://localhost:8000/docs) for API docs.

**Demo login:** `demo@tchoff.com` / `demo123` — creates unlimited games when logged in.

## Project structure

```
tchoff/
├── main.py           # App entry point
├── config.py         # Environment config
├── auth.py           # JWT + API key auth
├── database.py       # SQLAlchemy session
├── models.py         # User, Game, NPC, APIKey
├── schemas.py        # Pydantic validation
├── routers/         # API route handlers
│   ├── auth_routes.py
│   ├── games.py
│   ├── npcs.py
│   ├── public.py
│   └── chat.py
├── scripts/
│   ├── seed.py      # Demo data (python -m scripts.seed)
│   ├── create_key.py
│   └── migrate.py   # One-time DB migration
├── static/          # Frontend (HTML, CSS, JS)
├── data/            # SQLite DB (gitignored)
└── requirements.txt
```

## Architecture

| Layer | Purpose |
|-------|---------|
| **FastAPI** | REST API, validation, OpenAPI docs |
| **SQLAlchemy** | Games & NPCs stored in DB |
| **API Keys** | Auth for game management (create/list/update/delete) |
| **Public endpoints** | List games & NPCs, chat — no auth |
| **Grok (xAI)** | NPC dialogue generation |

## API Overview

### Public (no auth)
- `GET /api/public/games` — List all games
- `GET /api/public/npcs?game_id=slug` — List NPCs for a game

### Chat (auth required)
- `POST /api/chat` — Chat with an NPC (JWT or X-Api-Key)

### Auth
- `POST /api/auth/register` — Create account (`email`, `password`)
- `POST /api/auth/login` — Get JWT token
- `GET /api/auth/me` — Current user (requires `Authorization: Bearer <token>`)

### Management (JWT or `X-Api-Key`)
- `GET/POST /api/games` — List your games, create game
- `GET/PUT/DELETE /api/games/{game_id}` — Get, update, delete game
- `GET/POST /api/games/{game_id}/npcs` — List NPCs, create NPC
- `GET/PUT/DELETE /api/games/{game_id}/npcs/{npc_id}` — Get, update, delete NPC

## Creating an API Key

```bash
python -m scripts.create_key "My Game Studio" user@example.com
```

The user must exist. Use the printed key: `X-Api-Key: tchoff_xxx`

## Example: Create a Game via API

```bash
curl -X POST http://localhost:8000/api/games \
  -H "X-Api-Key: dev-key-do-not-use-in-production" \
  -H "Content-Type: application/json" \
  -d '{"name": "My RPG", "slug": "my-rpg"}'

curl -X POST http://localhost:8000/api/games/my-rpg/npcs \
  -H "X-Api-Key: dev-key-do-not-use-in-production" \
  -H "Content-Type: application/json" \
  -d '{"name": "Wizard", "slug": "wizard", "system_prompt": "You are a wise wizard. Keep replies short."}'
```

## Production Deploy

- **Database**: Set `DATABASE_URL` (e.g. `postgresql://...`) for PostgreSQL.
- **CORS**: Set `CORS_ORIGINS` to your frontend origins.
- **Run**: `uvicorn main:app --host 0.0.0.0 --port $PORT` (or use the Procfile for Heroku/Railway).

## Environment Variables

| Var | Required | Description |
|-----|----------|-------------|
| `XAI_API_KEY` | Yes (for chat) | xAI API key from [console.x.ai](https://console.x.ai) |
| `DATABASE_URL` | No | Defaults to SQLite in `./data/tchoff.db` |
| `PORT` | No | Default 8000 |
| `JWT_SECRET` | Yes (prod) | Min 32 chars; generate with `secrets.token_urlsafe(32)` |
| `CORS_ORIGINS` | No | Comma-separated origins (default `*`) |
| `DEBUG` | No | Enable reload (default false) |

## Security

See [SECURITY.md](SECURITY.md) for production hardening and vulnerability reporting.
