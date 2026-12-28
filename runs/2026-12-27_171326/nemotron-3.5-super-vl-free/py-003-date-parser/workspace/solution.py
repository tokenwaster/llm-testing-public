import re
from datetime import date


_MONTHS = {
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

_MONTH_ABBREV = {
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

_ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_SLASH_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
_FULL_MONTH_RE = re.compile(r"^([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})$")
_ABBREV_MONTH_RE = re.compile(r"^(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})$")


def _build_iso(year: int, month: int, day: int) -> str | None:
    try:
        date(year, month, day)
    except ValueError:
        return None
    return f"{year:04d}-{month:02d}-{day:02d}"


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    # Format 1: YYYY-MM-DD (already ISO)
    m = _ISO_RE.match(s)
    if m:
        return _build_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Format 2: D/M/YYYY or DD/MM/YYYY (day/month/year with slashes)
    m = _SLASH_RE.match(s)
    if m:
        return _build_iso(
            int(m.group(3)),  # year
            int(m.group(2)),  # month
            int(m.group(1)),  # day
        )

    # Format 3: Month Name D, YYYY (full English month name)
    m = _FULL_MONTH_RE.match(s)
    if m:
        month = _MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        return _build_iso(int(m.group(3)), month, int(m.group(2)))

    # Format 4: D Mon YYYY (3-letter English month abbreviation)
    m = _ABBREV_MONTH_RE.match(s)
    if m:
        month = _MONTH_ABBREV.get(m.group(2).lower())
        if month is None:
            return None
        return _build_iso(int(m.group(3)), month, int(m.group(1)))

    return None
