"""Normalize several common date representations to ISO ``YYYY-MM-DD``."""

from __future__ import annotations

import re
from datetime import date

__all__ = ["normalize_date"]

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

# 1. Already ISO: exactly YYYY-MM-DD.
_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")

# 2. day/month/year with slashes, day and month may be unpadded.
_DMY_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")

# 3. "March 5, 2024" (full month name).
_MONTH_NAME_RE = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")

# 4. "5 Mar 2024" (3-letter abbreviation).
_ABBR_RE = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")


def _build_iso(year: int, month: int, day: int) -> str | None:
    """Return the ISO string if the components form a real calendar date."""
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    """Convert a supported date string to ``YYYY-MM-DD`` or return ``None``.

    Supported formats:
        * ``2024-03-05``      (ISO, validated)
        * ``05/03/2024``      (day/month/year, padding optional)
        * ``March 5, 2024``   (full English month name)
        * ``5 Mar 2024``      (3-letter English month abbreviation)

    Surrounding whitespace is ignored and month names are case-insensitive.
    Anything that does not match one of these shapes, or that is not a real
    calendar date, yields ``None``.
    """
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    match = _ISO_RE.fullmatch(s)
    if match is not None:
        year, month, day = (int(part) for part in match.groups())
        return _build_iso(year, month, day)

    match = _DMY_RE.fullmatch(s)
    if match is not None:
        day, month, year = (int(part) for part in match.groups())
        return _build_iso(year, month, day)

    match = _MONTH_NAME_RE.fullmatch(s)
    if match is not None:
        name, day_text, year_text = match.groups()
        month = _FULL_MONTHS.get(name.lower())
        if month is None:
            return None
        return _build_iso(int(year_text), month, int(day_text))

    match = _ABBR_RE.fullmatch(s)
    if match is not None:
        day_text, name, year_text = match.groups()
        month = _ABBR_MONTHS.get(name.lower())
        if month is None:
            return None
        return _build_iso(int(year_text), month, int(day_text))

    return None
