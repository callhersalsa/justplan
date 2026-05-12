from pydantic import BaseModel
from datetime import date, datetime

from app.schemas.base import BaseSchema
from app.schemas.common import (
    SituationBadge,
    RiskLevel,
    SourceType,
    ConfidenceLevel,
)


# =========================================================
# METRICS
# =========================================================

class MetricCards(BaseSchema):
    plan_health_score: int
    pending_approvals: int
    at_risk_tasks: int
    overdue_tasks: int


# =========================================================
# PROJECT HEALTH
# =========================================================

class ProjectHealthBar(BaseSchema):
    project_id: str
    project_name: str
    health_score: int
    status: SituationBadge


# =========================================================
# RISKS
# =========================================================

class TopRiskItem(BaseSchema):
    risk_title: str
    impact_description: str
    risk_level: RiskLevel
    affected_task_ids: list[str]


# =========================================================
# ACTIVITY FEED
# =========================================================

class AgentActivityEntry(BaseSchema):
    timestamp: datetime
    description: str
    status_badge: str | None = None
    source_ref: str | None = None
    source_type: SourceType | None = None


# =========================================================
# ACTION REQUIRED
# =========================================================

class RequiresActionItem(BaseSchema):
    approval_id: str
    title: str
    confidence: ConfidenceLevel
    source_preview: str


# =========================================================
# DEADLINES
# =========================================================

class UpcomingDeadline(BaseSchema):
    task_id: str
    task_title: str
    project_name: str
    owner_name: str
    planned_due: date
    is_imminent: bool


# =========================================================
# FILTER (INPUT)
# =========================================================

class DashboardFilter(BaseModel):
    project_id: str | None = None
    time_range: str | None = None
    date_from: date | None = None
    date_to: date | None = None


# =========================================================
# RESPONSE
# =========================================================

class DashboardOut(BaseSchema):
    metrics: MetricCards
    project_health: list[ProjectHealthBar]
    top_risks: list[TopRiskItem]
    agent_activity: list[AgentActivityEntry]
    requires_action: list[RequiresActionItem]
    upcoming_deadlines: list[UpcomingDeadline]
    filter_applied: DashboardFilter