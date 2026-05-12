"""Domain model: communication (emails, meeting notes, chat messages)."""

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
    Text,
    Sequence,
    text
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.models.base import Base


# Chat Messages (C001)
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    chat_seq = Sequence('chat_id_seq', metadata=Base.metadata, start=1)

    chat_id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
        server_default=text("'C' || lpad(nextval('chat_id_seq')::text, 3, '0')")
    )
    
    thread_id: Mapped[str] = mapped_column(
        ForeignKey("threads.thread_id"),
        nullable=False
    )


    project_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("projects.project_id"),
        nullable=True,
    )

    sender_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("people.person_id"),
        nullable=True,
    )

    channel: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    # teams | slack | whatsapp | discord | internal

    message_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    # text | image | system | ai

    message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    reply_to_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("chat_messages.chat_id"),
        nullable=True,
    )

    timestamp: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP")
    )

    # Relationships
    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="chat_messages",
    )

    sender: Mapped["Person"] = relationship(
        "Person",
        back_populates="chat_messages",
    )

    reply_to: Mapped["ChatMessage"] = relationship(
        "ChatMessage",
        remote_side=[chat_id],
    )


# Emails (E001)
class Email(Base):
    __tablename__ = "emails"

    email_seq = Sequence('email_id_seq', metadata=Base.metadata, start=1)

    email_id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
        server_default=text("'E' || lpad(nextval('email_id_seq')::text, 3, '0')")
    )

    project_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("projects.project_id"),
        nullable=True,
    )

    sender_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("people.person_id"),
        nullable=True,
    )

    receive_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("people.person_id"),
        nullable=True,
    )

    subject: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    body: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    sent_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP")
    )

    # Relationships
    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="emails",
    )

    sender: Mapped["Person"] = relationship(
        "Person",
        foreign_keys=[sender_id],
        back_populates="emails_sent",
    )

    receiver: Mapped["Person"] = relationship(
        "Person",
        foreign_keys=[receive_id],
        back_populates="emails_received",
    )


# Meeting Notes (M001)

class MeetingNote(Base):
    __tablename__ = "meeting_notes"

    meeting_seq = Sequence('meeting_id_seq', metadata=Base.metadata, start=1)

    meeting_id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
        server_default=text("'M' || lpad(nextval('meeting_id_seq')::text, 3, '0')")
    )

    project_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("projects.project_id"),
        nullable=True,
    )

    meeting_datetime: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    title: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    attendees: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    notes_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Relationships
    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="meeting_notes",
    )
    
class Thread(Base):
    __tablename__ = "threads"

    thread_id: Mapped[str] = mapped_column(String(20), primary_key=True)