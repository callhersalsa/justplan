"""Expose main ORM models for easy import across the application."""

from app.models.base import Base

# Import key models needed globally
from app.models.task import Task
from app.models.snapshot import Snapshot
from app.models.project import Project
from app.models.people import Person
from app.models.approval import Approval

__all__ = [
    "Base",
    "Task",
    "Snapshot",
    "Project",
    "Person",
    "Approval",
]