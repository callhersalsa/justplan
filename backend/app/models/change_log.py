from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    DateTime,
    JSON,
    Integer, # Added for standard ID
    func     # Added for auto-timestamp
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.models.base import Base


class ChangeLog(Base):
    __tablename__ = "change_log"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    task_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("tasks.task_id"),
        nullable=False,
    )

    project_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("projects.project_id"),
        nullable=False,
    )

    approval_id: Mapped[str | None] = mapped_column(
        String(50), # Approvals usually have longer IDs
        ForeignKey("approvals.approval_id"),
        nullable=True,
    )

    changed_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    changed_by: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("people.person_id"),
        nullable=False,
    )

    field_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    old_value: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    new_value: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    change_summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str | None] = mapped_column(
        String(20),
        server_default="approved", # Default status
        nullable=True,
    )

    # Relationships
    task: Mapped["Task"] = relationship(
        "Task",
        back_populates="change_logs",
    )

    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="change_logs",
    )

    approval: Mapped["Approval"] = relationship(
        "Approval",
        back_populates="change_logs",
    )

    changer: Mapped["Person"] = relationship(
        "Person",
        back_populates="change_logs", # Ensure this matches back_populates in Person model
    )