from datetime import datetime, date
from pydantic import BaseModel

from app.schemas.base import BaseSchema
from app.schemas.common import ReviewStatus


# =========================================================
# Output model
# =========================================================

class ChangeLogEntry(BaseSchema):
    id: str
    task_id: str
    task_title: str
    project_id: str
    approval_id: str | None

    changed_at: datetime
    changed_by: str | None

    field_name: str | None
    old_value: dict | None
    new_value: dict | None

    change_summary: str
    status: ReviewStatus


class ChangeLogOut(BaseSchema):
    entries: list[ChangeLogEntry]
    total: int


# =========================================================
# Input filter (NOT ORM)
# =========================================================

class ChangeLogFilter(BaseModel):
    project_id: str | None = None
    task_id: str | None = None

    date_from: date | None = None
    date_to: date | None = None

    field_name: list[str] | None = None
    status: list[ReviewStatus] | None = None