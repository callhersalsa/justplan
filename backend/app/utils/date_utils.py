from datetime import date, timedelta, datetime
from typing import List

# ==============================================================
# CONSTANTS
# ==============================================================

WORKWEEK = [0, 1, 2, 3, 4]  # Monday–Friday
GLOBAL_HOLIDAYS: List[date] = [
    date(2026, 1, 1),   # New Year’s Day
    date(2026, 4, 3),   # Good Friday
    date(2026, 5, 1),   # Labor Day
    date(2026, 12, 25), # Christmas Day
    date(2026, 12, 26), # Boxing Day
]

# ==============================================================
# CORE TEMPORAL FUNCTIONS
# ==============================================================

def is_working_day(check_date: date) -> bool:
    """Returns True if check_date is a valid site working day."""
    return check_date.weekday() in WORKWEEK and check_date not in GLOBAL_HOLIDAYS


def add_working_days(start_date: date, days: int) -> date:
    """Add or subtract working days, skipping weekends & holidays."""
    current_date = start_date
    delta = 1 if days >= 0 else -1

    for _ in range(abs(days)):
        current_date += timedelta(days=delta)
        while not is_working_day(current_date):
            current_date += timedelta(days=delta)
    return current_date


def get_days_between(start: date, end: date) -> int:
    """Calculate the number of working days between two dates (exclusive of start, inclusive of end)."""
    if start > end:
        start, end = end, start
    days_count = 0
    check_date = start + timedelta(days=1)
    while check_date <= end:
        if is_working_day(check_date):
            days_count += 1
        check_date += timedelta(days=1)
    return days_count


def format_iso_to_aec(iso_str: str) -> str:
    """Converts an ISO 8601 string to 'DD-MMM-YYYY' format used in AEC schedules."""
    try:
        parsed = datetime.fromisoformat(iso_str).date()
    except ValueError:
        return iso_str
    return parsed.strftime("%d-%b-%Y")


def get_calendar_summary() -> str:
    """Provides a concise summary of upcoming holidays and work schedule overview."""
    upcoming = [d for d in GLOBAL_HOLIDAYS if d >= date.today()]
    formatted = ", ".join(d.strftime("%d-%b-%Y") for d in sorted(upcoming)) or "(No holidays scheduled)"
    return (
        f"Workweek: Monday–Friday ({len(WORKWEEK)} days) | "
        f"Upcoming site holidays: {formatted}"
    )