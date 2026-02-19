"""
NPCs CRUD. Requires JWT or API key.
"""

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from database import get_db
from models import Game, NPC, User
from schemas import NPCCreate, NPCUpdate

router = APIRouter(prefix="/games/{game_id}/npcs", tags=["npcs"])


def _get_owned_game(db, game_id: str, user_id: str) -> Game | None:
    return db.query(Game).filter(Game.user_id == user_id).filter(
        (Game.slug == game_id) | (Game.id == game_id)
    ).first()


@router.get("", response_model=dict)
def list_npcs(game_id: str, user: User = Depends(get_current_user)):
    """List NPCs for a game."""
    with get_db() as db:
        game = _get_owned_game(db, game_id, user.id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        npcs = db.query(NPC).filter(NPC.game_id == game.id).all()
        return {"npcs": [{"id": n.slug, "name": n.name, "slug": n.slug} for n in npcs]}


@router.post("", response_model=dict)
def create_npc(game_id: str, data: NPCCreate, user: User = Depends(get_current_user)):
    """Create an NPC in a game."""
    with get_db() as db:
        game = _get_owned_game(db, game_id, user.id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        existing = db.query(NPC).filter(NPC.game_id == game.id, NPC.slug == data.slug).first()
        if existing:
            raise HTTPException(status_code=409, detail="NPC with this slug already exists in this game")
        npc = NPC(
            game_id=game.id,
            slug=data.slug,
            name=data.name,
            system_prompt=data.system_prompt,
        )
        db.add(npc)
        db.commit()
        db.refresh(npc)
        return {"id": npc.slug, "name": npc.name, "slug": npc.slug}


@router.get("/{npc_id}", response_model=dict)
def get_npc(game_id: str, npc_id: str, user: User = Depends(get_current_user)):
    """Get an NPC by slug or UUID."""
    with get_db() as db:
        game = _get_owned_game(db, game_id, user.id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        npc = db.query(NPC).filter(NPC.game_id == game.id).filter(
            (NPC.slug == npc_id) | (NPC.id == npc_id)
        ).first()
        if not npc:
            raise HTTPException(status_code=404, detail="NPC not found")
        return {"id": npc.slug, "name": npc.name, "slug": npc.slug}


@router.put("/{npc_id}", response_model=dict)
def update_npc(game_id: str, npc_id: str, data: NPCUpdate, user: User = Depends(get_current_user)):
    """Update an NPC."""
    with get_db() as db:
        game = _get_owned_game(db, game_id, user.id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        npc = db.query(NPC).filter(NPC.game_id == game.id).filter(
            (NPC.slug == npc_id) | (NPC.id == npc_id)
        ).first()
        if not npc:
            raise HTTPException(status_code=404, detail="NPC not found")
        if data.name is not None:
            npc.name = data.name
        if data.slug is not None:
            if data.slug != npc.slug:
                existing = db.query(NPC).filter(NPC.game_id == game.id, NPC.slug == data.slug).first()
                if existing:
                    raise HTTPException(status_code=409, detail="NPC with this slug already exists")
            npc.slug = data.slug
        if data.system_prompt is not None:
            npc.system_prompt = data.system_prompt
        db.commit()
        db.refresh(npc)
        return {"id": npc.slug, "name": npc.name, "slug": npc.slug}


@router.delete("/{npc_id}", status_code=204)
def delete_npc(game_id: str, npc_id: str, user: User = Depends(get_current_user)):
    """Delete an NPC."""
    with get_db() as db:
        game = _get_owned_game(db, game_id, user.id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        npc = db.query(NPC).filter(NPC.game_id == game.id).filter(
            (NPC.slug == npc_id) | (NPC.id == npc_id)
        ).first()
        if not npc:
            raise HTTPException(status_code=404, detail="NPC not found")
        db.delete(npc)
        db.commit()
        return None
