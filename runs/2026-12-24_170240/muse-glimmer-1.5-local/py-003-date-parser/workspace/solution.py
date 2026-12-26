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
_LONG_RE = re.compile(r"([A-Za-z]+) (\d{1,2}), (\d{4})")
_SHORT_RE = re.compile(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})")


def _to_iso(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    m = _ISO_RE.fullmatch(s)
    if m:
        year, month, day = map(int, m.groups())
        return _to_iso(year, month, day)

    m = _SLASH_RE.fullmatch(s)
    if m:
        day, month, year = map(int, m.groups())
        return _to_iso(year, month, day)

    m = _LONG_RE.fullmatch(s)
    if m:
        month_name, day_str, year_str = m.groups()
        month = _FULL_MONTHS.get(month_name.lower())
        if month is None:
            return None
        return _to_iso(int(year_str), month, int(day_str))

    m = _SHORT_RE.fullmatch(s)
    if m:
        day_str, month_name, year_str = m.groups()
        month = _ABBR_MONTHS.get(month_name.lower())
        if month is None:
            return None
        return _to_iso(int(year_str), month, int(day_str))

    return None
