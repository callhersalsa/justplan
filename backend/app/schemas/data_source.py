from pydantic import BaseModel
from datetime import datetime, date

from app.schemas.base import BaseSchema
from app.schemas.common import SourceType


# =========================================================
# LIST VIEW
# =========================================================

class DataSourceListItem(BaseSchema):
    source_id: str
    source_type: SourceType
    sender: str
    timestamp: datetime
    subject_or_channel: str
    preview: str
    changes_extracted: int


# =========================================================
# DETAIL VIEW
# =========================================================

class EmailDetail(BaseSchema):
    email_id: str
    project_id: str
    sender: str
    receiver: str
    subject: str
    body: str
    sent_at: datetime
    highlighted_evidence: str | None = None


class ChatDetail(BaseSchema):
    chat_id: str
    project_id: str
    channel: str
    sender: str
    message_type: str
    message: str
    timestamp: datetime
    reply_to_id: str | None = None
    highlighted_evidence: str | None = None


class MeetingNoteDetail(BaseSchema):
    meeting_id: str
    project_id: str
    title: str
    meeting_datetime: datetime
    attendees: str
    notes_text: str
    highlighted_evidence: str | None = None


# =========================================================
# CREATE INPUTS
# =========================================================

class EmailCreate(BaseModel):
    project_id: str
    sent_datetime: datetime
    from_address: str
    to_address: str
    subject: str
    body: str


class ChatCreate(BaseModel):
    project_id: str
    channel: str
    timestamp: datetime
    sender: str
    message_type: str
    message: str
    reply_to_id: str | None = None


class MeetingNoteCreate(BaseModel):
    project_id: str
    meeting_datetime: datetime
    title: str
    attendees: str
    notes_text: str


# =========================================================
# FILTER
# =========================================================

class DataSourceFilter(BaseModel):
    project_id: str | None = None
    extraction_status: str | None = None
    date_from: date | None = None
    date_to: date | None = None


# =========================================================
# DETAIL WRAPPER RESPONSE
# =========================================================

class DataSourceDetailOut(BaseSchema):
    source_type: SourceType
    email: EmailDetail | None = None
    chat: ChatDetail | None = None
    meeting: MeetingNoteDetail | None = None