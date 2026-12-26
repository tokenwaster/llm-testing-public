from __future__ import annotations

import datetime
import re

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

_ABBR_MONTHS = {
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

_ISO_RE = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})$")
_SLASH_RE = re.compile(r"^([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})$")
_LONG_RE = re.compile(r"^([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})$")
_SHORT_RE = re.compile(r"^([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})$")


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    s = text.strip()
    year = month = day = None

    if m := _ISO_RE.match(s):
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
    elif m := _SLASH_RE.match(s):
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    elif m := _LONG_RE.match(s):
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        day, year = int(m.group(2)), int(m.group(3))
    elif m := _SHORT_RE.match(s):
        month = _ABBR_MONTHS.get(m.group(2).lower())
        if month is None:
            return None
        day, year = int(m.group(1)), int(m.group(3))
    else:
        return None

    try:
        dt = datetime.date(year, month, day)
    except ValueError:
        return None

    return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"
