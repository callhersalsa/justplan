"""Domain models: approvals."""

from datetime import datetime
from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Text,
    Float,
    Sequence,
    text,
    func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.models.base import Base


# =========================================================
# APPROVALS (A001)
# =========================================================

class Approval(Base):
    __tablename__ = "approvals"

    # Sequence for Approval ID
    approval_seq = Sequence('approval_id_seq', metadata=Base.metadata, start=1)

    approval_id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
        server_default=text("'A' || lpad(nextval('approval_id_seq')::text, 3, '0')")
    )

    project_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("projects.project_id"),
        nullable=True,
    )

    task_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("tasks.task_id"),
        nullable=True,
    )

    reviewer_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("people.person_id"),
        nullable=True,
    )

    change_type: Mapped[str | None] = mapped_column(String(50))
    risk_level: Mapped[str | None] = mapped_column(String(20))
    confidence: Mapped[float | None] = mapped_column(Float)

    ai_insight: Mapped[dict | None] = mapped_column(JSONB)
    proposed_changes: Mapped[dict | None] = mapped_column(JSONB)
    impact_analysis: Mapped[dict | None] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    review_note: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(String(100))

    review_status: Mapped[str] = mapped_column(
        String(20),
        server_default="Pending",
    )

    # Relationships
    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="approvals",
    )

    task: Mapped["Task"] = relationship(
        "Task",
        back_populates="approvals",
    )

    reviewer: Mapped["Person"] = relationship(
        "Person",
        back_populates="approvals",
    )

    sources: Mapped[list["ApprovalSource"]] = relationship(
        "ApprovalSource",
        back_populates="approval",
        cascade="all, delete-orphan",
    )

    clarifications: Mapped[list["Clarification"]] = relationship(
        "Clarification",
        back_populates="approval",
        cascade="all, delete-orphan",
    )


# APPROVAL SOURCES
class ApprovalSource(Base):
    __tablename__ = "approval_sources"

    # Sequence for Approval Source link
    source_seq = Sequence('approval_source_seq', metadata=Base.metadata, start=1)

    link_id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
        server_default=text("'AS' || lpad(nextval('approval_source_seq')::text, 3, '0')")
    )

    approval_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("approvals.approval_id"),
    )

    source_type: Mapped[str | None] = mapped_column(String(50))
    reference_id: Mapped[str | None] = mapped_column(String(100))

    approval: Mapped["Approval"] = relationship(
        "Approval",
        back_populates="sources",
    )