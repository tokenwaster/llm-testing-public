"""Normalize date strings in four accepted formats to ISO YYYY-MM-DD."""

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


def _to_iso(year: int, month: int, day: int) -> str | None:
    """Validate the calendar date and return it in ISO format, else None."""
    try:
        d = date(year, month, day)
    except ValueError:
        return None
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def normalize_date(text: str) -> str | None:
    """Convert a date string in one of four accepted formats to ISO format.

    Accepted formats:
      1. "2024-03-05"            (already ISO; validated)
      2. "05/03/2024" or "5/3/2024" (day/month/year)
      3. "March 5, 2024"          (full English month name)
      4. "5 Mar 2024"             (3-letter month abbreviation)

    Surrounding whitespace is tolerated; month names are case-insensitive.
    Returns None for anything that does not match or is not a real date.
    """
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    # 1. Already ISO: YYYY-MM-DD (strict, zero-padded)
    m = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", s)
    if m:
        return _to_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # 2. Day/Month/Year with slashes: D/M/YYYY (zero-padded or not)
    m = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", s)
    if m:
        return _to_iso(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    # 3. Full month name, day, comma, 4-digit year: "March 5, 2024"
    m = re.fullmatch(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})", s)
    if m:
        month = _MONTHS_FULL.get(m.group(1).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(2)))

    # 4. Day, 3-letter month abbreviation, 4-digit year: "5 Mar 2024"
    m = re.fullmatch(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})", s)
    if m:
        month = _MONTHS_ABBR.get(m.group(2).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(1)))

    return None
