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

class Clarification(Base):
    __tablename__ = "clarifications"

    clarification_seq = Sequence('clarification_id_seq', metadata=Base.metadata, start=1)

    clarification_id: Mapped[str] = mapped_column(
        String(20), 
        primary_key=True,
        server_default=text("'CLR' || lpad(nextval('clarification_id_seq')::text, 3, '0')")
    )

    clarification_type: Mapped[str] = mapped_column(String(30), nullable=False)

    project_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("projects.project_id"))
    task_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("tasks.task_id"))
    approval_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("approvals.approval_id"))

    title: Mapped[str] = mapped_column(String(255))
    question: Mapped[str] = mapped_column(Text)
    
    # Stores the "AI Reasoning" for why this clarification is needed
    ai_reasoning: Mapped[dict | None] = mapped_column(JSONB)

    urgency: Mapped[str | None] = mapped_column(String(20)) # low | medium | high
    status: Mapped[str | None] = mapped_column(String(20), server_default=text("'pending'"))

    # logic for the "One-time Inbox" confirmation
    requires_confirmation: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    resolved_at: Mapped[DateTime | None] = mapped_column(DateTime, nullable=True)
    resolution: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    messages: Mapped[list["ClarificationMessage"]] = relationship(
        "ClarificationMessage",
        back_populates="clarification",
        cascade="all, delete-orphan",
    )


class ClarificationMessage(Base):
    __tablename__ = "clarification_messages"

    clarification_message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        server_default=text("gen_random_uuid()")
    )

    clarification_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("clarifications.clarification_id"),
        nullable=False,
    )

    sender_role: Mapped[str] = mapped_column(String(20))
    message: Mapped[str] = mapped_column(Text)
        
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    clarification: Mapped["Clarification"] = relationship("Clarification", back_populates="messages")