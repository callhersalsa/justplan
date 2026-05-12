from datetime import datetime

from app.schemas.base import BaseSchema
from app.schemas.common import (
    SourceType,
    RiskLevel,
    ConfidenceLevel,
    ReviewStatus,
)


# =========================================================
# Nested Components
# =========================================================

class ApprovalSourceRef(BaseSchema):
    source_type: SourceType
    reference_id: str
    preview: str


class BeforeAfterField(BaseSchema):
    field_name: str
    before_value: str
    after_value: str


class AIInsightBlock(BaseSchema):
    why: str
    evidence: str
    interpretation: str


class ImpactSummary(BaseSchema):
    critical_path: bool
    affected_task_ids: list[str]
    affected_task_titles: list[str]
    estimated_delay_days: int
    resource_conflicts: list[str]


class ConfidenceDetail(BaseSchema):
    score: float
    level: ConfidenceLevel
    deductions: list[str]


# =========================================================
# Main Approval DTO
# =========================================================

class ApprovalCardOut(BaseSchema):
    approval_id: str
    task_id: str
    task_title: str
    project_id: str | None

    change_type: str
    risk_level: RiskLevel

    confidence: ConfidenceDetail
    sources: list[ApprovalSourceRef]

    ai_insight: AIInsightBlock
    comparison: list[BeforeAfterField]

    downstream_impact: str | None
    impact_summary: ImpactSummary

    review_status: ReviewStatus

    created_at: datetime
    reviewed_at: datetime | None = None
    reviewed_by: str | None = None
    review_note: str | None = None


# =========================================================
# List View (UI Optimization)
# =========================================================

class ApprovalListItem(BaseSchema):
    approval_id: str
    task_title: str
    task_id: str
    project_id: str
    change_type: str

    confidence: ConfidenceLevel
    source_preview: str

    review_status: ReviewStatus
    created_at: datetime


# =========================================================
# Actions
# =========================================================

class ApprovalRejectRequest(BaseSchema):
    reason: str


class ApprovalApproveRequest(BaseSchema):
    note: str | None = None


class ApprovalFilter(BaseSchema):
    risk_level: list[RiskLevel] | None = None
    change_type: list[str] | None = None
    confidence: list[ConfidenceLevel] | None = None