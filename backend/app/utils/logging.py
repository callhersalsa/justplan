from __future__ import annotations
import logging
import traceback
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict

# ==============================================================
# ENUMS / CONSTANTS
# ==============================================================

class LogCategory(str, Enum):
    AGENT_THOUGHT = "AGENT_THOUGHT"
    DATA_INGESTION = "DATA_INGESTION"
    SYSTEM_ERROR = "SYSTEM_ERROR"
    USER_ACTION = "USER_ACTION"


class AgentName(str, Enum):
    ORCHESTRATOR = "ORCHESTRATOR"
    EXTRACTION = "EXTRACTION"
    IMPACT = "IMPACT"
    RISK = "RISK"
    CLARIFICATION = "CLARIFICATION"

# ==============================================================
# LOGGER CONFIGURATION
# ==============================================================

def _configure_root_logger() -> logging.Logger:
    logger = logging.getLogger("SentinelAEC")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(agent)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

ROOT_LOGGER = _configure_root_logger()

# ==============================================================
# LOGGING UTILITIES
# ==============================================================

def get_agent_logger(agent_name: str) -> logging.Logger:
    """Returns a specialized logger with agent metadata bound."""
    class AgentAdapter(logging.LoggerAdapter):
        def process(self, msg, kwargs):
            kwargs["extra"] = kwargs.get("extra", {})
            kwargs["extra"].update({"agent": agent_name})
            return msg, kwargs

    return AgentAdapter(ROOT_LOGGER, {"agent": agent_name})


def format_activity_log(agent: str, action: str, detail: str, status: str) -> Dict[str, Any]:
    """Standardizes the dictionary structure for DB logging and UI feed."""
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "action": action,
        "detail": detail,
        "status": status,
        "summary": f"[{agent}] {action}: {detail[:100]}...",
    }


def log_exception(error: Exception, context: Dict[str, Any] | None = None) -> None:
    """Captures exception stack traces with optional context for debugging."""
    logger = get_agent_logger("SYSTEM")
    context_info = f" Context: {context}" if context else ""
    stack = traceback.format_exc()
    logger.error(f"Exception captured: {error}{context_info}\n{stack}")


def capture_agent_thought(agent: str, thought: str) -> None:
    """Logs internal reasoning steps for display in the frontend's 'AI Thinking' view."""
    logger = get_agent_logger(agent)
    log_entry = format_activity_log(
        agent=agent,
        action="agent_thought",
        detail=thought,
        status=LogCategory.AGENT_THOUGHT.value,
    )
    logger.info(f"{log_entry['summary']}")