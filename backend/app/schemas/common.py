from enum import Enum

from app.schemas.base import BaseSchema


# =========================================================
# CORE TASK DOMAIN ENUMS
# =========================================================

class TaskStatus(str, Enum):
    NOT_STARTED = "Not Started"
    IN_PROGRESS = "In Progress"
    BLOCKED = "Blocked"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class DependencyType(str, Enum):
    FS = "FS"
    SS = "SS"
    FF = "FF"
    
class Discipline(str, Enum):
    PMO = "PMO"
    MEP = "MEP"
    DIGITAL = "Digital"
    CIVIL = "Civil"
    SUSTAINABILITY = "Sustainability"
    ARCHITECTURE = "Architecture"
    COST = "Cost"
    STRUCTURAL = "Structural"

class Users(str, Enum):
    ID = "ID"
    NAME = "NAME"

class Projects(str, Enum):
    ID = "ID"
    NAME = "NAME"
# =========================================================
# APPROVAL SYSTEM ENUMS
# =========================================================

class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ConfidenceLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ReviewStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"

# =========================================================
# DATA SOURCE ENUMS
# =========================================================

class SourceType(str, Enum):
    EMAIL = "Email"
    MEETING = "Meeting"
    CHAT = "Chat"
    FILE = "File"


# =========================================================
# CHATBOT DOMAIN ENUMS
# =========================================================

class ChatRole(str, Enum):
    USER = "User"
    ASSISTANT = "Assistant"
    SYSTEM = "System"


class ChatSessionStatus(str, Enum):
    ACTIVE = "Active"
    CLOSED = "Closed"


# =========================================================
# CLARIFICATION DOMAIN ENUMS
# =========================================================

class ClarificationStatus(str, Enum):
    PENDING = "Pending"
    RESOLVED = "Resolved"
    IGNORED = "Ignored"


class ClarificationUrgency(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ClarificationSenderRole(str, Enum):
    USER = "User"
    ASSISTANT = "Assistant"
    REVIEWER = "Reviewer"
    SYSTEM = "System"

# =========================================================
# OPTIONAL UI ENUMS
# =========================================================

class WorkloadLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    OVERLOADED = "Overloaded"


class SnapshotType(str, Enum):
    BASELINE = "Baseline"
    CURRENT = "Current"


class SituationBadge(str, Enum):
    ON_TRACK = "On Track"
    AT_RISK = "At Risk"
    CRITICAL = "Critical"


# =========================================================
# SHARED RESPONSE MODELS
# =========================================================

class ProjectSummary(BaseSchema):
    project_id: str
    project_name: str | None = None
    progress_pct: float | None = None
    health_status: str | None = None
    situation_badge: SituationBadge | None = None


class TaskSummary(BaseSchema):
    task_id: str
    task_title: str | None = None
    project_id: str | None = None
    status: str | None = None
    percent_complete: int | None = None


class PersonSummary(BaseSchema):
    person_id: str
    display_name: str | None = None
    role: str | None = None
    discipline: str | None = None
    region: str | None = None 