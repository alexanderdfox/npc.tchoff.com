"""
Chat with NPCs. Public endpoint - no auth required.
"""

from fastapi import APIRouter, HTTPException
from openai import OpenAI

from config import XAI_API_KEY, GROK_MODEL, GROK_MAX_TOKENS, GROK_TEMPERATURE
from database import get_db
from models import Game, NPC
from schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(data: ChatRequest):
    """
    Send a message to an NPC and get a Grok-generated reply.
    Public - no authentication required.
    """
    if not XAI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Chat service unavailable. XAI_API_KEY not configured.",
        )

    with get_db() as db:
        game = db.query(Game).filter((Game.slug == data.game_id) | (Game.id == data.game_id)).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        npc = db.query(NPC).filter(NPC.game_id == game.id).filter(
            (NPC.slug == data.npc_id) | (NPC.id == data.npc_id)
        ).first()
        if not npc:
            raise HTTPException(status_code=404, detail="NPC not found")

    messages = [
        {"role": "system", "content": npc.system_prompt},
        *[{"role": m.role, "content": m.content} for m in data.history[-20:]],
        {"role": "user", "content": data.message.strip()},
    ]

    client = OpenAI(
        api_key=XAI_API_KEY,
        base_url="https://api.x.ai/v1",
        timeout=60.0,
    )

    completion = client.chat.completions.create(
        model=GROK_MODEL,
        messages=messages,
        max_tokens=GROK_MAX_TOKENS,
        temperature=GROK_TEMPERATURE,
    )
    reply = completion.choices[0].message.content

    return ChatResponse(reply=reply)
