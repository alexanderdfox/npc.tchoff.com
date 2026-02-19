"""
Pydantic schemas for API validation and serialization.
"""

from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=100)


class TokenResponse(BaseModel):
    token: str
    user: dict


class UserOut(BaseModel):
    id: str
    email: str


# --- Game ---
class GameBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9_-]+$")


class GameCreate(GameBase):
    pass


class GameUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    slug: str | None = Field(None, min_length=1, max_length=100, pattern=r"^[a-z0-9_-]+$")


class GameOut(BaseModel):
    id: str
    name: str
    slug: str

    class Config:
        from_attributes = True


# --- NPC ---
class NPCBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9_-]+$")
    system_prompt: str = Field(..., min_length=1, max_length=8192)


class NPCCreate(NPCBase):
    pass


class NPCUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    slug: str | None = Field(None, min_length=1, max_length=100, pattern=r"^[a-z0-9_-]+$")
    system_prompt: str | None = Field(None, min_length=1, max_length=8192)


class NPCOut(BaseModel):
    id: str
    name: str
    slug: str

    class Config:
        from_attributes = True


# --- Chat (public, no auth) ---
class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., max_length=4096)


class ChatRequest(BaseModel):
    game_id: str = Field(..., description="Game slug or UUID")
    npc_id: str = Field(..., description="NPC slug or UUID")
    message: str = Field(..., min_length=1, max_length=4096)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    reply: str
