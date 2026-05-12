"""Domain model: snapshots, plan_snapshots."""

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Snapshot(Base):
    __tablename__ = "snapshots"

    # Using standard auto-incrementing integer for internal tracking
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    task_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("tasks.task_id"))
    project_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("projects.project_id"))
    owner_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("people.person_id"))

    task_title: Mapped[str | None] = mapped_column(String(255))
    discipline: Mapped[str | None] = mapped_column(String(100))

    planned_start: Mapped[Date | None] = mapped_column(Date)
    planned_due: Mapped[Date | None] = mapped_column(Date)

    status: Mapped[str | None] = mapped_column(String(50))
    percent_complete: Mapped[int | None] = mapped_column(Integer)
    priority: Mapped[str | None] = mapped_column(String(50))

    notes: Mapped[str | None] = mapped_column(Text)
    
    # Stores the raw state or descriptive name of the snapshot
    snapshot: Mapped[str | None] = mapped_column(String(255))
    
    # It's usually good to know when the snapshot was taken
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="snapshots")
    project: Mapped["Project"] = relationship("Project", back_populates="snapshots")
    owner: Mapped["Person"] = relationship("Person", back_populates="snapshots")


class PlanSnapshot(Base):
    __tablename__ = "plan_snapshots"

    # Using standard auto-incrementing integer
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    project_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("projects.project_id"))

    snapshot_date: Mapped[DateTime | None] = mapped_column(DateTime, server_default=func.now())
    
    # Store large blob of JSON data for the plan state
    snapshot_data: Mapped[str | None] = mapped_column(Text)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="plan_snapshots")