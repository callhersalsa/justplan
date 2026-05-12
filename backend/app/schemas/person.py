from pydantic import BaseModel

from app.schemas.base import BaseSchema
from app.schemas.common import WorkloadLevel


# =========================================================
# CREATE INPUT
# =========================================================

class PersonCreate(BaseModel):
    display_name: str
    role: str
    discipline: str
    region: str
    email: str


# =========================================================
# SHARED / NESTED
# =========================================================

class ProjectMini(BaseModel):
    project_id: str
    project_name: str


# =========================================================
# OUTPUT
# =========================================================

class PersonOut(BaseSchema):
    person_id: str
    display_name: str
    initials: str
    role: str
    discipline: str
    region: str
    email: str
    workload_level: WorkloadLevel 
    active_task_count: int
    projects: list[ProjectMini]


# =========================================================
# FILTER
# =========================================================

class PersonFilter(BaseModel):
    workload_level: list[WorkloadLevel] | None = None
    discipline: list[str] | None = None
    region: list[str] | None = None