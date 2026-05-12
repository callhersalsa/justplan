from pydantic import BaseModel
from datetime import date

from app.schemas.base import BaseSchema
from app.schemas.common import SnapshotType


# =========================================================
# FIELD DIFF
# =========================================================

class SnapshotFieldDiff(BaseModel):
    field_name: str
    baseline_value: str
    current_value: str


# =========================================================
# COMPARISON OUTPUT
# =========================================================

class SnapshotComparisonOut(BaseSchema):
    task_id: str
    task_title: str
    project_id: str
    has_changes: bool
    diffs: list[SnapshotFieldDiff]
    snapshot_type: SnapshotType
    comparison_generated_at: date


# =========================================================
# SNAPSHOT DETAIL OUTPUT
# =========================================================

class SnapshotOut(BaseSchema):
    snapshot_id: str
    task_id: str
    project_id: str
    owner_id: str
    snapshot_type: SnapshotType
    task_title: str
    discipline: str | None = None
    planned_start: date | None = None
    planned_due: date | None = None
    status: str
    percent_complete: int
    priority: str | None = None
    notes: str | None = None