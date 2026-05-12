"""Domain model: tasks, dependencies."""

from __future__ import annotations

from sqlalchemy import Date, ForeignKey, Integer, String, Text, DateTime, Sequence, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from datetime import datetime

class Task(Base):
    __tablename__ = "tasks"

    # Define sequence for Task ID (T001, T002...)
    task_seq = Sequence('task_id_seq', metadata=Base.metadata, start=1)

    task_id: Mapped[str] = mapped_column(
        String(20), 
        primary_key=True,
        server_default=text("'T' || lpad(nextval('task_id_seq')::text, 3, '0')")
    )

    project_id: Mapped[str] = mapped_column(String(20), ForeignKey("projects.project_id"), nullable=False)
    owner_id: Mapped[str] = mapped_column(String(20), ForeignKey("people.person_id"), nullable=False)

    task_title: Mapped[str | None] = mapped_column(String)
    discipline: Mapped[str | None] = mapped_column(String)

    planned_start: Mapped[Date | None] = mapped_column(Date)
    planned_due: Mapped[Date | None] = mapped_column(Date)

    status: Mapped[str | None] = mapped_column(String)

    percent_complete: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    priority: Mapped[str | None] = mapped_column(String)
    notes: Mapped[str | None] = mapped_column(Text)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="tasks")
    owner: Mapped["Person"] = relationship("Person", back_populates="tasks")

    approvals: Mapped[list["Approval"]] = relationship("Approval", back_populates="task")
    snapshots: Mapped[list["Snapshot"]] = relationship("Snapshot", back_populates="task")
    ai_insights: Mapped[list["TaskAIInsight"]] = relationship("TaskAIInsight", back_populates="task")

    # Dependencies
    successor_dependencies: Mapped[list["Dependency"]] = relationship(
        "Dependency",
        foreign_keys="Dependency.predecessor_task_id",
        back_populates="predecessor_task",
    )

    predecessor_dependencies: Mapped[list["Dependency"]] = relationship(
        "Dependency",
        foreign_keys="Dependency.successor_task_id",
        back_populates="successor_task",
    )

class Dependency(Base):
    __tablename__ = "dependencies"

    # 1. Define the sequence for Dependency ID
    dependency_seq = Sequence('dependency_id_seq', metadata=Base.metadata, start=1)

    # 2. Generate format: D001, D002, etc.
    dependency_id: Mapped[str] = mapped_column(
        String(20), 
        primary_key=True,
        server_default=text("'D' || lpad(nextval('dependency_id_seq')::text, 3, '0')")
    )

    predecessor_task_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("tasks.task_id"),
        nullable=False,
    )

    successor_task_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("tasks.task_id"),
        nullable=False,
    )

    dependency_type: Mapped[str | None] = mapped_column(String(10))  # e.g., FS, SS, FF

    # Relationships
    predecessor_task: Mapped["Task"] = relationship(
        "Task",
        foreign_keys=[predecessor_task_id],
        back_populates="successor_dependencies",
    )

    successor_task: Mapped["Task"] = relationship(
        "Task",
        foreign_keys=[successor_task_id],
        back_populates="predecessor_dependencies",
    )
    
# class TaskAIInsight(Base):
#     __tablename__ = "task_ai_insights"

#     id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
#     task_id: Mapped[str] = mapped_column(String(20), ForeignKey("tasks.task_id"), nullable=False)
#     summary: Mapped[str] = mapped_column(String)
#     generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

#     task: Mapped["Task"] = relationship("Task", back_populates="ai_insights")