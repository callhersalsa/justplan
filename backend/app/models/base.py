"""Domain model base."""

from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """
    Base class for all database models.
    All 13 tables (Project, Task, Approval, etc.) will inherit from this class.
    """
    pass