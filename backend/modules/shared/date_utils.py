"""
Date utility functions
"""

from datetime import date


def parse_date_or_none(date_str: str) -> date | None:
    """Parse ISO date string to date object, return None on error"""
    try:
        return date.fromisoformat(date_str)
    except (TypeError, ValueError):
        return None

