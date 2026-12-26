from __future__ import annotations

from datetime import date
import re

_FULL_MONTHS: dict[str, int] = {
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

_ABBR_MONTHS: dict[str, int] = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}

_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL_MONTH_RE = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_ABBR_MONTH_RE = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")


def normalize_date(text: str) -> str | None:
    """Convert a supported date string to ISO YYYY-MM-DD, or return None."""
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    if match := _ISO_RE.fullmatch(s):
        year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
    elif match := _SLASH_RE.fullmatch(s):
        day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
    elif match := _FULL_MONTH_RE.fullmatch(s):
        month_num = _FULL_MONTHS.get(match.group(1).lower())
        if month_num is None:
            return None
        month = month_num
        day = int(match.group(2))
        year = int(match.group(3))
    elif match := _ABBR_MONTH_RE.fullmatch(s):
        month_num = _ABBR_MONTHS.get(match.group(2).lower())
        if month_num is None:
            return None
        day = int(match.group(1))
        month = month_num
        year = int(match.group(3))
    else:
        return None

    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
