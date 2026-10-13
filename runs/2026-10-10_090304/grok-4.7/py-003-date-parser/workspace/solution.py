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

_ISO_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_SLASH_RE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_FULL_RE = re.compile(r"([A-Za-z]+) (\d{1,2}), (\d{4})")
_ABBREV_RE = re.compile(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})")


def _to_iso(year: int, month: int, day: int) -> str | None:
    try:
        parsed = date(year, month, day)
    except ValueError:
        return None
    return f"{parsed.year:04d}-{parsed.month:02d}-{parsed.day:02d}"


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()
    if not s:
        return None

    match = _ISO_RE.fullmatch(s)
    if match:
        year, month, day = (int(part) for part in match.groups())
        return _to_iso(year, month, day)

    match = _SLASH_RE.fullmatch(s)
    if match:
        day, month, year = (int(part) for part in match.groups())
        return _to_iso(year, month, day)

    match = _FULL_RE.fullmatch(s)
    if match:
        month = _FULL_MONTHS.get(match.group(1).lower())
        if month is None:
            return None
        day = int(match.group(2))
        year = int(match.group(3))
        return _to_iso(year, month, day)

    match = _ABBREV_RE.fullmatch(s)
    if match:
        month = _ABBREV_MONTHS.get(match.group(2).lower())
        if month is None:
            return None
        day = int(match.group(1))
        year = int(match.group(3))
        return _to_iso(year, month, day)

    return None
