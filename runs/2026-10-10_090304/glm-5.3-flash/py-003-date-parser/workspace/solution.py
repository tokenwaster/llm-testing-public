from __future__ import annotations

import re
from datetime import date

# Full English month names -> month number (matched case-insensitively via .lower()).
_FULL_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}

# 3-letter English month abbreviations -> month number.
_ABBR_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

# Format 1: ISO "YYYY-MM-DD" (zero-padded).
_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
# Format 2: day/month/year with slashes, zero-padding optional: "05/03/2024", "5/3/2024".
_DMY_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
# Format 3: full month name, day, comma, 4-digit year: "March 5, 2024".
_FULL_NAME_RE = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")
# Format 4: day, 3-letter month abbreviation, 4-digit year: "5 Mar 2024".
_ABBR_RE = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")


def normalize_date(text: str) -> str | None:
    """Convert a date string in one of four supported formats to ISO YYYY-MM-DD.

    Supported formats:
      1. "2024-03-05"            (ISO, zero-padded)
      2. "05/03/2024" or "5/3/2024"  (day/month/year)
      3. "March 5, 2024"         (full English month name, day, comma, year)
      4. "5 Mar 2024"            (day, 3-letter month abbreviation, year)

    Surrounding whitespace is tolerated and month names are case-insensitive.
    Returns None for anything that doesn't match a supported format or is not
    a real calendar date (e.g. "31/02/2024").
    """
    if not isinstance(text, str):
        return None

    s = text.strip()

    def to_iso(year: int, month: int, day: int) -> str | None:
        try:
            return date(year, month, day).isoformat()
        except ValueError:
            return None

    # Format 1: already ISO — validate it is a real calendar date.
    m = _ISO_RE.fullmatch(s)
    if m:
        return to_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Format 2: day/month/year.
    m = _DMY_RE.fullmatch(s)
    if m:
        return to_iso(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    # Format 3: "Month D, YYYY" with full month name.
    m = _FULL_NAME_RE.fullmatch(s)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        return to_iso(int(m.group(3)), month, int(m.group(2)))

    # Format 4: "D Mon YYYY" with 3-letter abbreviation.
    m = _ABBR_RE.fullmatch(s)
    if m:
        month = _ABBR_MONTHS.get(m.group(2).lower())
        if month is None:
            return None
        return to_iso(int(m.group(3)), month, int(m.group(1)))

    return None
