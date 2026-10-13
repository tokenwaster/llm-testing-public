from __future__ import annotations

import re
from datetime import date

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

_MONTH_ABBREVIATIONS = {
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
_DMY_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL_MONTH_RE = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_ABBREV_MONTH_RE = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")


def _to_iso(year: int, month: int, day: int) -> str | None:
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
    if match:
        year, month, day = map(int, match.groups())
        return _to_iso(year, month, day)

    match = _DMY_SLASH_RE.fullmatch(s)
    if match:
        day, month, year = map(int, match.groups())
        return _to_iso(year, month, day)

    match = _FULL_MONTH_RE.fullmatch(s)
    if match:
        month_name, day, year = match.groups()
        month = _FULL_MONTHS.get(month_name.lower())
        if month is None:
            return None
        return _to_iso(int(year), month, int(day))

    match = _ABBREV_MONTH_RE.fullmatch(s)
    if match:
        day, month_abbrev, year = match.groups()
        month = _MONTH_ABBREVIATIONS.get(month_abbrev.lower())
        if month is None:
            return None
        return _to_iso(int(year), month, int(day))

    return None
