"""
Database models for games and NPCs.
"""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.sqlite import CHAR
from sqlalchemy.orm import declarative_base, relationship

from config import DATABASE_URL

Base = declarative_base()


def gen_uuid():
    return str(uuid4())


class User(Base):
    """User accounts for login. Games belong to users."""

    __tablename__ = "users"

    id = Column(CHAR(36), primary_key=True, default=gen_uuid)
    email = Column(String(255), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    games = relationship("Game", back_populates="owner_user")
    api_keys = relationship("APIKey", back_populates="user")


class APIKey(Base):
    """API keys identify game creators. Belong to a user."""

    __tablename__ = "api_keys"

    id = Column(CHAR(36), primary_key=True, default=gen_uuid)
    user_id = Column(CHAR(36), ForeignKey("users.id"), nullable=True)  # nullable for migration
    name = Column(String(255), nullable=False)
    key_hash = Column(String(64), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="api_keys")


class Game(Base):
    """A game contains NPCs. Owned by a user."""

    __tablename__ = "games"

    id = Column(CHAR(36), primary_key=True, default=gen_uuid)
    user_id = Column(CHAR(36), ForeignKey("users.id"), nullable=False)
    slug = Column(String(100), nullable=False)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner_user = relationship("User", back_populates="games")
    npcs = relationship("NPC", back_populates="game", cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("user_id", "slug", name="uq_game_user_slug"),)


class NPC(Base):
    """An NPC belongs to a game. Has a name and system prompt for Grok."""

    __tablename__ = "npcs"

    id = Column(CHAR(36), primary_key=True, default=gen_uuid)
    game_id = Column(CHAR(36), ForeignKey("games.id", ondelete="CASCADE"), nullable=False)
    slug = Column(String(100), nullable=False)  # e.g. "innkeeper"
    name = Column(String(255), nullable=False)
    system_prompt = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    game = relationship("Game", back_populates="npcs")

    __table_args__ = (UniqueConstraint("game_id", "slug", name="uq_npc_game_slug"),)


def get_engine():
    from sqlalchemy.engine import create_engine
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    )
    return engine


def init_db(engine=None):
    engine = engine or get_engine()
    Base.metadata.create_all(engine)
    return engine
