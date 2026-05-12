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

from app.models.associations import project_members
from app.models.project import project_members, Project

from app.models.base import Base
from datetime import datetime

class Person(Base):
    __tablename__ = "people"

    # Define a sequence for Person ID
    person_seq = Sequence('person_id_seq', metadata=Base.metadata, start=1)

    # Automatically generates format: P001, P002, etc.
    person_id: Mapped[str] = mapped_column(
        String(20), 
        primary_key=True, 
        server_default=text("'P' || lpad(nextval('person_id_seq')::text, 3, '0')")
    )

    display_name: Mapped[str | None] = mapped_column(String)
    role: Mapped[str | None] = mapped_column(String)
    discipline: Mapped[str | None] = mapped_column(String)
    region: Mapped[str | None] = mapped_column(String)
    email: Mapped[str | None] = mapped_column(String)


    # Relationships
    projects: Mapped[list["Project"]] = relationship(
        "Project",
        secondary=project_members,
        back_populates="members",
    )

    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="owner",
    )

    approvals: Mapped[list["Approval"]] = relationship(
        "Approval",
        back_populates="reviewer",
    )

    chat_messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage",
        back_populates="sender",
    )

    emails_sent: Mapped[list["Email"]] = relationship(
        "Email",
        foreign_keys="Email.sender_id",
        back_populates="sender",
    )

    emails_received: Mapped[list["Email"]] = relationship(
        "Email",
        foreign_keys="Email.receive_id",
        back_populates="receiver",
    )

    snapshots: Mapped[list["Snapshot"]] = relationship(
        "Snapshot",
        back_populates="owner",
    )

    # Computed properties (not stored in DB)
    _cached_workload = None
    _active_tasks = None
    _projects = None

    @hybrid_property
    def workload_level(self):
        return self._cached_workload

    @hybrid_property
    def active_tasks(self):
        return self._active_tasks

    @hybrid_property
    def projects_summary(self):
        if self._projects:
            return [
                {"project_id": p.project_id, "project_name": p.project_name}
                for p in self._projects
            ]
        return []
            