"""
SQLAlchemy models for DeepBrix database tables.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, String, Integer, Text, ForeignKey, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

Base = declarative_base()


class Session(Base):
    """Chess game analysis session."""
    __tablename__ = "sessions"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    pgn_content = Column(Text, nullable=False)
    player_name = Column(String(255), nullable=True)

    # Relationships
    blunders = relationship("Blunder", back_populates="session", cascade="all, delete-orphan")
    bias_profile = relationship("BiasProfile", back_populates="session", uselist=False, cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Session(id={self.id}, player={self.player_name}, created={self.created_at})>"


class Blunder(Base):
    """Individual blunder/mistake in a chess game."""
    __tablename__ = "blunders"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id = Column(PGUUID(as_uuid=True), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    move_number = Column(Integer, nullable=False)
    move_san = Column(String(10), nullable=False)
    fen = Column(Text, nullable=False)
    cp_loss = Column(Integer, nullable=False)
    best_move = Column(String(10), nullable=False)
    bias_type = Column(String(50), nullable=True)
    bias_score = Column(Integer, nullable=True)
    citation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    session = relationship("Session", back_populates="blunders")

    def __repr__(self):
        return f"<Blunder(move={self.move_number}.{self.move_san}, cp_loss={self.cp_loss}, bias={self.bias_type})>"


class BiasProfile(Base):
    """Cognitive bias profile for a chess game session."""
    __tablename__ = "bias_profiles"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id = Column(PGUUID(as_uuid=True), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, unique=True)
    sunk_cost_fallacy = Column(Integer, default=0)
    tunnel_vision = Column(Integer, default=0)
    overconfidence_bias = Column(Integer, default=0)
    confirmation_bias = Column(Integer, default=0)
    availability_heuristic = Column(Integer, default=0)
    loss_aversion = Column(Integer, default=0)
    anchoring_bias = Column(Integer, default=0)
    salience_bias = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    session = relationship("Session", back_populates="bias_profile")

    def to_dict(self):
        """Convert bias profile to dictionary."""
        return {
            "sunk_cost_fallacy": self.sunk_cost_fallacy,
            "tunnel_vision": self.tunnel_vision,
            "overconfidence_bias": self.overconfidence_bias,
            "confirmation_bias": self.confirmation_bias,
            "availability_heuristic": self.availability_heuristic,
            "loss_aversion": self.loss_aversion,
            "anchoring_bias": self.anchoring_bias,
            "salience_bias": self.salience_bias,
        }

    def __repr__(self):
        return f"<BiasProfile(session_id={self.session_id})>"


class KnowledgeVector(Base):
    """Vector embeddings for RAG knowledge base."""
    __tablename__ = "knowledge_vectors"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(384), nullable=True)  # all-MiniLM-L6-v2 dimension
    source_document = Column(String(255), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    meta_data = Column(JSON, nullable=True)  # Renamed from 'metadata' (reserved name)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    def __repr__(self):
        return f"<KnowledgeVector(source={self.source_document}, chunk={self.chunk_index})>"


class ChatMessage(Base):
    """Chat conversation history."""
    __tablename__ = "chat_messages"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id = Column(PGUUID(as_uuid=True), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    sources = Column(JSON, nullable=True)  # Source citations for assistant messages
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    session = relationship("Session", back_populates="chat_messages")

    def __repr__(self):
        return f"<ChatMessage(role={self.role}, session_id={self.session_id})>"

# Made with Bob
