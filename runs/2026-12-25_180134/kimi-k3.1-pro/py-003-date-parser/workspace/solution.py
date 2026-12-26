import re
from datetime import date


_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_LONG_MONTH_RE = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_SHORT_MONTH_RE = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")

_MONTH_NAMES = {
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

_MONTH_ABBREVIATIONS = {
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
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    value = text.strip()

    match = _ISO_RE.fullmatch(value)
    if match:
        year, month, day = (int(part) for part in match.groups())
        return _to_iso(year, month, day)

    match = _SLASH_RE.fullmatch(value)
    if match:
        day, month, year = (int(part) for part in match.groups())
        return _to_iso(year, month, day)

    match = _LONG_MONTH_RE.fullmatch(value)
    if match:
        month_name, day_text, year_text = match.groups()
        month = _MONTH_NAMES.get(month_name.casefold())
        if month is None:
            return None
        return _to_iso(int(year_text), month, int(day_text))

    match = _SHORT_MONTH_RE.fullmatch(value)
    if match:
        day_text, month_name, year_text = match.groups()
        month = _MONTH_ABBREVIATIONS.get(month_name.casefold())
        if month is None:
            return None
        return _to_iso(int(year_text), month, int(day_text))

    return None
