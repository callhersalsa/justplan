"""Domain models: chatbot."""

from __future__ import annotations
import uuid
from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
    Text,
    Boolean,
    text,
    Sequence,
    JSON
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.models.base import Base

class ChatbotSession(Base):
    __tablename__ = "chatbot_sessions"

    session_seq = Sequence('session_id_seq', metadata=Base.metadata, start=1)

    session_id: Mapped[str] = mapped_column(
        String(20), 
        primary_key=True,
        server_default=text("'SESS' || lpad(nextval('session_id_seq')::text, 3, '0')")
    )

    project_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("projects.project_id"),
        nullable=True,
    )

    session_type: Mapped[str] = mapped_column(String(30), server_default=text("'general'"))
    
    source_type: Mapped[str | None] = mapped_column(String(50)) # e.g., 'meeting_note'
    source_id: Mapped[str | None] = mapped_column(String(20))   # e.g., 'M001'

    started_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    
    context_data: Mapped[dict | None] = mapped_column(JSONB)
    
    status: Mapped[str | None] = mapped_column(String(20), server_default=text("'active'"))

    project: Mapped["Project"] = relationship("Project", back_populates="chatbot_sessions")
    messages: Mapped[list["ChatbotMessage"]] = relationship(
        "ChatbotMessage",
        back_populates="session",
        cascade="all, delete-orphan",
    )


class ChatbotMessage(Base):
    __tablename__ = "chatbot_messages"

    message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        server_default=text("gen_random_uuid()")
    )

    session_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("chatbot_sessions.session_id"),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(String(20)) # user | assistant | system
    content: Mapped[str] = mapped_column(Text)
    
    attachment_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    session: Mapped["ChatbotSession"] = relationship("ChatbotSession", back_populates="messages")
