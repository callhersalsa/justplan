from datetime import datetime
from pydantic import BaseModel

from app.schemas.base import BaseSchema
from app.schemas.common import (
    SourceType,
    ChatRole,
    ChatSessionStatus,
    ClarificationSenderRole,
    ClarificationStatus,
    RiskLevel,
)


# =========================================================
# CHATBOT (General AI Assistant)
# =========================================================

class ChatbotMessageIn(BaseModel):
    session_id: str | None = None
    project_id: str | None = None
    message: str


class ChatbotMessageOut(BaseSchema):
    message_id: str
    session_id: str
    role: ChatRole
    content: str
    attachment_url: str | None = None
    created_at: datetime


class ChatbotSessionOut(BaseSchema):
    session_id: str
    project_id: str | None
    status: ChatSessionStatus
    started_at: datetime | None


# =========================================================
# CLARIFICATION (ONE-TIME WORKFLOW)
# =========================================================

class ClarificationMessageIn(BaseModel):
    message: str


class ClarificationMessageOut(BaseSchema):
    clarification_message_id: str
    clarification_id: str
    sender_role: ClarificationSenderRole
    message: str
    created_at: datetime | None


class ClarificationListItem(BaseSchema):
    clarification_id: str
    title: str
    urgency: RiskLevel
    source_id: str | None
    task_id: str | None
    created_at: datetime
    status: ClarificationStatus


class ClarificationDetailOut(BaseSchema):
    clarification_id: str
    project_id: str | None
    task_id: str | None
    title: str
    question: str
    urgency: RiskLevel | None
    status: ClarificationStatus
    created_at: datetime
    resolved_at: datetime | None
    resolution: str | None


class ClarificationAnswerIn(BaseModel):
    clarification_id: str
    answer: str


class ClarificationResultOut(BaseSchema):
    clarification_id: str
    resolved: bool
    items_queued: int
    message: str