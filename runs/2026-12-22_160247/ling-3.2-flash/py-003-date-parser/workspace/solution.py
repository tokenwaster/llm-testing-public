from __future__ import annotations

import re
from datetime import date

_MONTHS_FULL = {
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

_MONTHS_ABBR = {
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

_RE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_RE_SLASH = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_RE_MONTH_FIRST = re.compile(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})")
_RE_MONTH_ABBR = re.compile(r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})")


def _make_iso(year: int, month: int, day: int) -> str | None:
    """Build an ISO date string, or None if not a real calendar date."""
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    """Normalize a supported date string to ISO ``YYYY-MM-DD``.

    Supported formats (surrounding whitespace tolerated):
      1. "2024-03-05"  (ISO; validated and returned)
      2. "05/03/2024"  (day/month/year, zero-padded or not)
      3. "March 5, 2024" (full month name, case-insensitive)
      4. "5 Mar 2024" (3-letter month abbreviation, case-insensitive)

    Returns None for anything else or for invalid calendar dates.
    """
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    # 1. Already ISO.
    m = _RE_ISO.fullmatch(s)
    if m:
        return _make_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # 2. day/month/year with slashes.
    m = _RE_SLASH.fullmatch(s)
    if m:
        return _make_iso(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    # 3. "March 5, 2024".
    m = _RE_MONTH_FIRST.fullmatch(s)
    if m:
        month = _MONTHS_FULL.get(m.group(1).lower())
        if month is None:
            return None
        return _make_iso(int(m.group(3)), month, int(m.group(2)))

    # 4. "5 Mar 2024".
    m = _RE_MONTH_ABBR.fullmatch(s)
    if m:
        month = _MONTHS_ABBR.get(m.group(2).lower())
        if month is None:
            return None
        return _make_iso(int(m.group(3)), month, int(m.group(1)))

    return None
