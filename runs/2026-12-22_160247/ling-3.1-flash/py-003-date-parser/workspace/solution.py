from __future__ import annotations

import re
from datetime import date

_MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

_MONTH_ABBREVIATIONS = {name[:3]: num for name, num in _MONTHS.items()}

_ISO_PATTERN = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_PATTERN = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_LONG_MONTH_PATTERN = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")
_SHORT_MONTH_PATTERN = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")


def _iso_or_none(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    """Convert a date string in one of four supported formats to ISO YYYY-MM-DD."""
    if not isinstance(text, str):
        return None

    s = text.strip()

    # Format 1: already ISO, e.g. "2024-03-05"
    match = _ISO_PATTERN.fullmatch(s)
    if match:
        return _iso_or_none(
            int(match.group(1)), int(match.group(2)), int(match.group(3))
        )

    # Format 2: day/month/year with slashes, e.g. "05/03/2024" or "5/3/2024"
    match = _SLASH_PATTERN.fullmatch(s)
    if match:
        return _iso_or_none(
            int(match.group(3)), int(match.group(2)), int(match.group(1))
        )

    # Format 3: full month name, e.g. "March 5, 2024"
    match = _LONG_MONTH_PATTERN.fullmatch(s)
    if match:
        month = _MONTHS.get(match.group(1).lower())
        if month is None:
            return None
        return _iso_or_none(int(match.group(3)), month, int(match.group(2)))

    # Format 4: 3-letter month abbreviation, e.g. "5 Mar 2024"
    match = _SHORT_MONTH_PATTERN.fullmatch(s)
    if match:
        month = _MONTH_ABBREVIATIONS.get(match.group(2).lower())
        if month is None:
            return None
        return _iso_or_none(int(match.group(3)), month, int(match.group(1)))

    return None
