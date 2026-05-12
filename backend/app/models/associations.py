from sqlalchemy import Table, Column, String, ForeignKey
from app.models.base import Base

project_members = Table(
    "project_members",
    Base.metadata,
    Column("project_id", String, ForeignKey("projects.project_id"), primary_key=True),
    Column("person_id", String, ForeignKey("people.person_id"), primary_key=True),
)