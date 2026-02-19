"""
Public endpoints (no auth) for listing games and NPCs. Used by frontends/players.
"""

from fastapi import APIRouter, HTTPException

from database import get_db
from models import Game, NPC

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/games", response_model=dict)
def list_games_public():
    """List all games. No authentication required."""
    with get_db() as db:
        games = db.query(Game).order_by(Game.name).all()
        return {"games": [{"id": g.slug, "name": g.name, "slug": g.slug} for g in games]}


@router.get("/npcs", response_model=dict)
def list_npcs_public(game_id: str):
    """List NPCs for a game. Query: game_id (slug or UUID). No auth required."""
    with get_db() as db:
        game = db.query(Game).filter((Game.slug == game_id) | (Game.id == game_id)).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        npcs = db.query(NPC).filter(NPC.game_id == game.id).order_by(NPC.name).all()
        return {"npcs": [{"id": n.slug, "name": n.name, "slug": n.slug} for n in npcs]}
