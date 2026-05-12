"""Domain model: projects, people, project_members."""

from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    Integer,
    String,
    Table,
    select,
    func,
    text,
    Sequence,
    DateTime  # Added for ID generation
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.hybrid import hybrid_property

from app.models.base import Base
from datetime import datetime

from app.models.associations import project_members


# Project
class Project(Base):
    __tablename__ = "projects"

    # Define a sequence for Project ID
    project_seq = Sequence('project_id_seq', metadata=Base.metadata, start=1)

    # Automatically generates format: PRJ001, PRJ002, etc.
    project_id: Mapped[str] = mapped_column(
        String(20), 
        primary_key=True, 
        server_default=text("'PRJ' || lpad(nextval('project_id_seq')::text, 3, '0')")
    )
    
    project_name: Mapped[str | None] = mapped_column(String)
    region: Mapped[str | None] = mapped_column(String)
    start_date: Mapped[Date | None] = mapped_column(Date)
    target_end_date: Mapped[Date | None] = mapped_column(Date)
    contract_type: Mapped[str | None] = mapped_column(String)
    status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )  
      
    # Relationships

    members: Mapped[list["Person"]] = relationship(
        "Person",
        secondary=project_members,
        back_populates="projects",
    )
        
    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="project",
    )

    approvals: Mapped[list["Approval"]] = relationship(
        "Approval",
        back_populates="project",
    )

    chat_messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage",
        back_populates="project",
    )

    emails: Mapped[list["Email"]] = relationship(
        "Email",
        back_populates="project",
    )

    meeting_notes: Mapped[list["MeetingNote"]] = relationship(
        "MeetingNote",
        back_populates="project",
    )

    snapshots: Mapped[list["Snapshot"]] = relationship(
        "Snapshot",
        back_populates="project",
    )

    plan_snapshots: Mapped[list["PlanSnapshot"]] = relationship(
        "PlanSnapshot",
        back_populates="project",
    )

    chatbot_sessions: Mapped[list["ChatbotSession"]] = relationship(
        "ChatbotSession",
        back_populates="project",
    )

    clarifications: Mapped[list["Clarification"]] = relationship(
        "Clarification",
        back_populates="project",
    )
    
    change_logs: Mapped[list["ChangeLogEntry"]] = relationship(
        "ChangeLogEntry",
        back_populates="project",
    )
    

# Computed property to calculate project progress based on related tasks
    @hybrid_property
    def progress(self) -> int:
        if not self.tasks:
            return 0
        values = [t.percent_complete for t in self.tasks if t.percent_complete is not None]
        if not values:
            return 0
        return int(sum(values) / len(values))

    @progress.expression
    @classmethod
    def _progress_expression(cls):
        from app.models.task import Task
        return (
            select(func.coalesce(func.avg(Task.percent_complete), 0))
            .where(Task.project_id == cls.project_id)
            .scalar_subquery()
        )
