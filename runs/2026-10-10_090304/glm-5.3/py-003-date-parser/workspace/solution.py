from __future__ import annotations

import re
from datetime import date

# Mapping of full English month names -> month number.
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

# Mapping of 3-letter English month abbreviations -> month number.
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

# 1) Already ISO: YYYY-MM-DD (zero-padded month and day).
_ISO_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")

# 2) Day/Month/Year with slashes; day and month 1-2 digits, year 4 digits.
_SLASH_RE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")

# 3) Full month name, day, comma, 4-digit year.
_FULL_NAME_RE = re.compile(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})")

# 4) Day, 3-letter month abbreviation, 4-digit year.
_ABBR_RE = re.compile(r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})")


def _to_iso(year: int, month: int, day: int) -> str | None:
    """Return the ISO YYYY-MM-DD string, or None if not a real calendar date."""
    try:
        return date(year, month, day).isoformat()
    except (ValueError, OverflowError):
        return None


def normalize_date(text: str) -> str | None:
    """Convert a date string in one of four supported formats to ISO YYYY-MM-DD.

    Supported formats:
      1. "2024-03-05"      (ISO, zero-padded)
      2. "05/03/2024"      (day/month/year; day and month optionally zero-padded)
      3. "March 5, 2024"   (full English month name, day, comma, year)
      4. "5 Mar 2024"      (day, 3-letter month abbreviation, year)

    Surrounding whitespace is tolerated and month names are case-insensitive.
    Returns None for anything that does not match one of the four formats or
    is not a real calendar date.
    """
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    # Format 1: already ISO.
    m = _ISO_RE.fullmatch(s)
    if m:
        return _to_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Format 2: day/month/year with slashes.
    m = _SLASH_RE.fullmatch(s)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return _to_iso(year, month, day)

    # Format 3: full month name, day, comma, year.
    m = _FULL_NAME_RE.fullmatch(s)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(2)))

    # Format 4: day, 3-letter month abbreviation, year.
    m = _ABBR_RE.fullmatch(s)
    if m:
        month = _ABBR_MONTHS.get(m.group(2).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(1)))

    return None
