"""
Games CRUD. Requires JWT or API key.
"""

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from database import get_db
from models import Game, User
from schemas import GameCreate, GameUpdate

router = APIRouter(prefix="/games", tags=["games"])


@router.get("", response_model=dict)
def list_games(user: User = Depends(get_current_user)):
    """List all games owned by the authenticated user."""
    with get_db() as db:
        games = db.query(Game).filter(Game.user_id == user.id).all()
        return {"games": [{"id": g.slug, "name": g.name, "slug": g.slug} for g in games]}


@router.post("", response_model=dict)
def create_game(data: GameCreate, user: User = Depends(get_current_user)):
    """Create a new game."""
    with get_db() as db:
        existing = db.query(Game).filter(
            Game.user_id == user.id,
            Game.slug == data.slug,
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="Game with this slug already exists")
        game = Game(
            user_id=user.id,
            slug=data.slug,
            name=data.name,
        )
        db.add(game)
        db.commit()
        db.refresh(game)
        return {"id": game.slug, "name": game.name, "slug": game.slug}


@router.get("/{game_id}", response_model=dict)
def get_game(game_id: str, user: User = Depends(get_current_user)):
    """Get a game by slug or UUID."""
    with get_db() as db:
        game = db.query(Game).filter(Game.user_id == user.id).filter(
            (Game.slug == game_id) | (Game.id == game_id)
        ).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        return {"id": game.slug, "name": game.name, "slug": game.slug}


@router.put("/{game_id}", response_model=dict)
def update_game(game_id: str, data: GameUpdate, user: User = Depends(get_current_user)):
    """Update a game."""
    with get_db() as db:
        game = db.query(Game).filter(Game.user_id == user.id).filter(
            (Game.slug == game_id) | (Game.id == game_id)
        ).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        if data.name is not None:
            game.name = data.name
        if data.slug is not None:
            if data.slug != game.slug:
                existing = db.query(Game).filter(
                    Game.user_id == user.id,
                    Game.slug == data.slug,
                ).first()
                if existing:
                    raise HTTPException(status_code=409, detail="Game with this slug already exists")
            game.slug = data.slug
        db.commit()
        db.refresh(game)
        return {"id": game.slug, "name": game.name, "slug": game.slug}


@router.delete("/{game_id}", status_code=204)
def delete_game(game_id: str, user: User = Depends(get_current_user)):
    """Delete a game and its NPCs."""
    with get_db() as db:
        game = db.query(Game).filter(Game.user_id == user.id).filter(
            (Game.slug == game_id) | (Game.id == game_id)
        ).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        db.delete(game)
        db.commit()
        return None
