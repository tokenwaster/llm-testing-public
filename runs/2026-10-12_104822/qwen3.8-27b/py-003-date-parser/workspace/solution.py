from __future__ import annotations

import re
from datetime import date

_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL_MONTH_RE = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_ABBREV_MONTH_RE = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")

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


def _to_iso(day: int, month: int, year: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    match = _ISO_RE.fullmatch(s)
    if match is not None:
        year, month, day = map(int, match.groups())
        return _to_iso(day, month, year)

    match = _SLASH_RE.fullmatch(s)
    if match is not None:
        day, month, year = map(int, match.groups())
        return _to_iso(day, month, year)

    match = _FULL_MONTH_RE.fullmatch(s)
    if match is not None:
        month = _FULL_MONTHS.get(match.group(1).lower())
        if month is None:
            return None
        day = int(match.group(2))
        year = int(match.group(3))
        return _to_iso(day, month, year)

    match = _ABBREV_MONTH_RE.fullmatch(s)
    if match is not None:
        month = _ABBREV_MONTHS.get(match.group(2).lower())
        if month is None:
            return None
        day = int(match.group(1))
        year = int(match.group(3))
        return _to_iso(day, month, year)

    return None
