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

_ISO_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_SLASH_RE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_FULL_RE = re.compile(r"([A-Za-z]+) (\d{1,2}), (\d{4})")
_ABBR_RE = re.compile(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})")


def _to_iso(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    text = text.strip()

    m = _ISO_RE.fullmatch(text)
    if m:
        return _to_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = _SLASH_RE.fullmatch(text)
    if m:
        return _to_iso(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    m = _FULL_RE.fullmatch(text)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(2)))

    m = _ABBR_RE.fullmatch(text)
    if m:
        month = _ABBR_MONTHS.get(m.group(2).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(1)))

    return None
