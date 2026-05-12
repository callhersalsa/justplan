from __future__ import annotations
from enum import Enum
from datetime import datetime, date
from typing import List, Tuple, Optional

from app.utils import logging as log_utils
from app.utils import date_utils

# ==============================================================
# Deduction Constants
# ==============================================================
DEDUCTION_OWNER_NOT_MENTIONED = 0.30
DEDUCTION_DATE_NOT_EXPLICIT = 0.20
DEDUCTION_NON_WORKING_DAY = 0.15
DEDUCTION_SOURCE_CHAT = 0.15
DEDUCTION_SOURCE_EMAIL = 0.05
DEDUCTION_CONTRADICTS_PLAN = 0.25
DEDUCTION_NO_TASK_MATCH = 0.10

# Threshold
THRESHOLD_HIGH = 0.75
THRESHOLD_MEDIUM = 0.50

logger = log_utils.get_agent_logger("Confidence")


# ==============================================================
# ROUTE
# ==============================================================
class ConfidenceRoute(str, Enum):
    QUEUE = "QUEUE"
    QUEUE_NEEDS_REVIEW = "QUEUE_NEEDS_REVIEW"
    HOLD = "HOLD"


# ==============================================================
# DATE NORMALIZER (FIX CRASH)
# ==============================================================
def normalize_date(value) -> Optional[date]:
    if value is None:
        return None

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).date()
        except Exception:
            return None

    return None


# ==============================================================
# MAIN CONFIDENCE ENGINE
# ==============================================================
def calculate_confidence(
    owner_mentioned: bool = True,
    date_explicit: bool = True,
    is_chat: bool = False,
    contradicts_plan: bool = False,
    is_email: bool = False,
    is_meeting: bool = False,
    task_match_found: bool = True,
    proposed_date: Optional[date] = None,
) -> Tuple[float, List[str]]:

    score = 1.0
    deductions: List[str] = []

    if not owner_mentioned:
        score -= DEDUCTION_OWNER_NOT_MENTIONED
        deductions.append("Owner not mentioned")

    if not date_explicit:
        score -= DEDUCTION_DATE_NOT_EXPLICIT
        deductions.append("Date not explicit")

    # FIX: normalize string → date
    proposed_date = normalize_date(proposed_date)

    if proposed_date and not date_utils.is_working_day(proposed_date):
        score -= DEDUCTION_NON_WORKING_DAY
        deductions.append("Proposed date falls on non-working day")

    if is_chat:
        score -= DEDUCTION_SOURCE_CHAT
        deductions.append("Source is chat message")

    if is_email:
        score -= DEDUCTION_SOURCE_EMAIL
        deductions.append("Source is email")

    if is_meeting:
        deductions.append("Source is meeting note")

    if contradicts_plan:
        score -= DEDUCTION_CONTRADICTS_PLAN
        deductions.append("Contradicts existing plan")

    if not task_match_found:
        score -= DEDUCTION_NO_TASK_MATCH
        deductions.append("No task match found")

    score = max(score, 0.0)
    score = round(score, 2)

    logger.info(f"Confidence set to {score} — Top deduction: {deductions[0] if deductions else 'None'}")

    return score, deductions


# ==============================================================
# ROUTER
# ==============================================================
def route(score: float) -> ConfidenceRoute:
    if score >= THRESHOLD_HIGH:
        return ConfidenceRoute.QUEUE
    elif score >= THRESHOLD_MEDIUM:
        return ConfidenceRoute.QUEUE_NEEDS_REVIEW
    return ConfidenceRoute.HOLD


# ==============================================================
# HELPERS
# ==============================================================
def format_deductions(deductions: List[str]) -> str:
    return "No deductions applied." if not deductions else "; ".join(deductions)


def explain_confidence(score: float, deductions: List[str]) -> str:
    route_decision = route(score)
    msg = f"Confidence = {score:.2f} → Route: {route_decision.value}."

    if deductions:
        msg += f" Deductions: {', '.join(deductions)}."

    logger.info(msg)
    return msg