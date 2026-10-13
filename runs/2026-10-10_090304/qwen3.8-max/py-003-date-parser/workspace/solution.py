from __future__ import annotations

import re
from datetime import date

_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL_MONTH_RE = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")
_ABBREV_MONTH_RE = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")

_FULL_MONTHS = {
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

_ABBREV_MONTHS = {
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


def _format_date(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    s = text.strip()

    m = _ISO_RE.fullmatch(s)
    if m:
        return _format_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = _SLASH_RE.fullmatch(s)
    if m:
        day = int(m.group(1))
        month = int(m.group(2))
        year = int(m.group(3))
        return _format_date(year, month, day)

    m = _FULL_MONTH_RE.fullmatch(s)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is not None:
            return _format_date(int(m.group(3)), month, int(m.group(2)))
        return None

    m = _ABBREV_MONTH_RE.fullmatch(s)
    if m:
        month = _ABBREV_MONTHS.get(m.group(2).lower())
        if month is not None:
            return _format_date(int(m.group(3)), month, int(m.group(1)))

    return None
