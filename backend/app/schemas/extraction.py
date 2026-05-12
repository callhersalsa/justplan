from pydantic import BaseModel
from datetime import datetime
from app.schemas.common import SourceType


class ExtractedChange(BaseModel):
    """Represents a single detected change from a text source such as emails or documents.
    Contains contextual and semantic information about the task modification.
    """

    task_id: str | None
    task_title_mentioned: str
    change_type: str
    proposed_value: str
    current_value: str | None
    evidence: str
    ambiguous: bool


class ExtractionResult(BaseModel):
    """Represents a full extraction run result.
    Includes identified changes, their contextual metadata, and confidence metrics.
    """

    source_ref: str
    source_type: SourceType
    changes: list[ExtractedChange]
    confidence: float
    confidence_deductions: list[str]
    agent_run_id: str
    processed_at: datetime


class IngestionRequest(BaseModel):
    """Payload definition for ingestion requests made to the extraction API.
    Used to send new text sources or documents for change extraction.
    """

    source_type: SourceType
    project_id: str
    content: str
    sender: str | None = None
    timestamp: datetime | None = None
    file_url: str | None = None


class IngestionResponse(BaseModel):
    """Response schema describing the outcomes of an ingestion operation.
    Details how many items were processed, queued, or held for clarification.
    """

    source_id: str
    agent_run_id: str
    changes_found: int
    items_queued: int
    items_held: int
    clarifications_created: int
from pydantic import BaseModel
from datetime import datetime

from app.schemas.base import BaseSchema
from app.schemas.common import SourceType


# =========================================================
# EXTRACTED CHANGES
# =========================================================

class ExtractedChange(BaseModel):
    task_id: str | None
    task_title_mentioned: str
    change_type: str
    proposed_value: str
    current_value: str | None
    evidence: str
    ambiguous: bool


# =========================================================
# EXTRACTION RESULT (OUTPUT)
# =========================================================

class ExtractionResult(BaseSchema):
    source_ref: str
    source_type: SourceType
    changes: list[ExtractedChange]
    confidence: float
    confidence_deductions: list[str]
    agent_run_id: str
    processed_at: datetime


# =========================================================
# INGESTION (INPUT)
# =========================================================

class IngestionRequest(BaseModel):
    source_type: SourceType
    project_id: str
    content: str
    sender: str | None = None
    timestamp: datetime | None = None
    file_url: str | None = None


# =========================================================
# INGESTION RESULT (OUTPUT)
# =========================================================

class IngestionResponse(BaseSchema):
    source_id: str
    agent_run_id: str
    changes_found: int
    items_queued: int
    items_held: int
    clarifications_created: int
    message: str