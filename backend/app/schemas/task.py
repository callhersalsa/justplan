from pydantic import BaseModel
from datetime import date

from app.schemas.base import BaseSchema
from app.schemas.common import (
    TaskStatus,
    TaskPriority,
    SituationBadge,
    DependencyType,
)
from app.schemas.change_log import ChangeLogEntry

from typing import Optional


# =========================================================
# DEPENDENCY
# =========================================================

class DependencyOut(BaseSchema):
    dependency_id: str
    task_id: str
    task_title: str
    dependency_type: DependencyType
    direction: str

# =========================================================
# BASE TASK (INPUT)
# =========================================================

class TaskBase(BaseModel):
    task_title: str
    project_id: str
    owner_id: str
    discipline: str | None = None
    priority: TaskPriority
    planned_start: date | None = None
    planned_due: date | None = None

class TaskCreate(TaskBase):
    pass


# =========================================================
# OUTPUT - LIST VIEW
# =========================================================

class TaskCreateOut(TaskBase, BaseSchema):
    task_id: str
    owner_name: str
    status: TaskStatus
    percent_complete: int

class TaskOut(TaskBase, BaseSchema):
    task_id: str
    owner_name: str
    status: TaskStatus
    percent_complete: int

    # computed in SQL, NOT Python
    situation: SituationBadge

# =========================================================
# OUTPUT - DETAIL VIEW
# =========================================================

class TaskDetailOut(TaskOut):
    notes: Optional[str] | None = None
    dependencies: Optional[list[DependencyOut]] = None
    ai_insights: Optional[str] | None = None
    change_log: Optional[list[ChangeLogEntry]] = None


# =========================================================
# UPDATE INPUT (PATCH)
# =========================================================

class TaskUpdate(BaseModel):
    status: TaskStatus | None = None
    percent_complete: int | None = None
    planned_due: date | None = None
    owner_id: str | None = None
    notes: Optional[str] | None = None