from __future__ import annotations

import re
from datetime import date

_FULL_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
    "june": 6, "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}

_ABBR_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

_ISO_RE = re.compile(r"\A(\d{4})-(\d{2})-(\d{2})\Z")
_SLASH_RE = re.compile(r"\A(\d{1,2})/(\d{1,2})/(\d{4})\Z")
_FULL_RE = re.compile(r"\A([A-Za-z]+) (\d{1,2}), (\d{4})\Z")
_ABBR_RE = re.compile(r"\A(\d{1,2}) ([A-Za-z]{3}) (\d{4})\Z")


def _make_iso(year: int, month: int, day: int) -> str | None:
    try:
        date(year, month, day)
    except ValueError:
        return None
    return "{:04d}-{:02d}-{:02d}".format(year, month, day)


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()

    # 1. Already ISO: YYYY-MM-DD (zero-padded). Validate and return it.
    m = _ISO_RE.match(s)
    if m:
        return _make_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # 2. DD/MM/YYYY with slashes, zero-padded or not.
    m = _SLASH_RE.match(s)
    if m:
        day = int(m.group(1))
        month = int(m.group(2))
        year = int(m.group(3))
        return _make_iso(year, month, day)

    # 3. Full English month name, day, comma, 4-digit year.
    m = _FULL_RE.match(s)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        day = int(m.group(2))
        year = int(m.group(3))
        return _make_iso(year, month, day)

    # 4. Day, 3-letter English month abbreviation, 4-digit year.
    m = _ABBR_RE.match(s)
    if m:
        month = _ABBR_MONTHS.get(m.group(2).lower())
        if month is None:
            return None
        day = int(m.group(1))
        year = int(m.group(3))
        return _make_iso(year, month, day)

    return None
