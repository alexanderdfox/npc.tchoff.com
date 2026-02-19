"""
Chat with NPCs. Requires authentication (JWT or API key). Rate limited.
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from openai import OpenAI

from auth import get_current_user
from config import XAI_API_KEY, GROK_MODEL, GROK_MAX_TOKENS, GROK_TEMPERATURE
from database import get_db
from models import Game, NPC, User
from rate_limit import check_chat_rate
from schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("", response_model=ChatResponse)
def chat(data: ChatRequest, request: Request, user: User = Depends(get_current_user)):
    """
    Send a message to an NPC and get a Grok-generated reply.
    Requires authentication. Rate limited (30/min per user).
    """
    check_chat_rate(user.id)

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
