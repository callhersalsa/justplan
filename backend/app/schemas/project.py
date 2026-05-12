from pydantic import Field
from datetime import date, datetime
from typing import List, Optional
from fastapi import Query

from app.schemas.base import BaseSchema
from app.schemas.common import SituationBadge
from app.schemas.change_log import ChangeLogEntry


# =========================================================
# CREATE INPUT (Used for POST /api/projects/)
# =========================================================

class ProjectCreate(BaseSchema):
    """
    Input for creating a new project. 
    project_id is NOT required as Postgres generates PRJxxx automatically.
    """
    project_name: str
    region: str
    start_date: date
    target_end_date: date
    contract_type: str

class ProjectOut(BaseSchema):
    project_id: str     
    project_name: str
    region: str
    start_date: date
    target_end_date: date
    contract_type: str
    status: SituationBadge

# =========================================================
# SHARED / NESTED COMPONENTS
# =========================================================

class MemberSummary(BaseSchema):
    person_id: str      # Format: 'P001'
    display_name: str
    initials: str


class AIInsight(BaseSchema):
    summary: str
    generated_at: datetime


# =========================================================
# OUTPUT - LIST / CARD
# =========================================================

class ProjectCardOut(BaseSchema):
    project_id: str      # Format: 'PRJ001'
    project_name: str
    region: str
    contract_type: str
    status: SituationBadge | None = None
    progress: int = Field(0, ge=0, le=100)
    tasks_completed: int = 0
    tasks_total: int = 0
    target_end_date: date
    members: List[MemberSummary] = []

# =========================================================
# OUTPUT - DETAIL
# =========================================================

class ProjectDetailOut(ProjectCardOut):
    region: str
    contract_type: str
    start_date: date
    ai_insight: Optional[AIInsight] = None
    change_log: List[ChangeLogEntry] = []


# =========================================================
# FILTER
# =========================================================

class ProjectFilter(BaseSchema):
    status: Optional[List[SituationBadge]] = Query(None)
    region: Optional[List[str]] = Query(None)
    contract_type: Optional[List[str]] = Query(None)