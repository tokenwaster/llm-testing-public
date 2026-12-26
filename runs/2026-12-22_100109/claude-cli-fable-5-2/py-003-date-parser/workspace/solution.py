import re
from datetime import date

_MONTHS_FULL = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}
_MONTHS_ABBR = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

_RE_ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_RE_SLASH = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_RE_LONG = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s+([0-9]{4})")
_RE_ABBR = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")


def _build(year: int, month: int | None, day: int) -> str | None:
    if month is None:
        return None
    try:
        d = date(year, month, day)
    except ValueError:
        return None
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()

    m = _RE_ISO.fullmatch(s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = _RE_SLASH.fullmatch(s)
    if m:
        return _build(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    m = _RE_LONG.fullmatch(s)
    if m:
        month = _MONTHS_FULL.get(m.group(1).lower())
        return _build(int(m.group(3)), month, int(m.group(2)))

    m = _RE_ABBR.fullmatch(s)
    if m:
        month = _MONTHS_ABBR.get(m.group(2).lower())
        return _build(int(m.group(3)), month, int(m.group(1)))

    return None
