import re
from datetime import date

_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_DMY_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL_MONTH_RE = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")
_ABBR_MONTH_RE = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")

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


def _make_iso(year: int, month: int, day: int) -> str | None:
    try:
        valid_date = date(year, month, day)
    except ValueError:
        return None
    return f"{valid_date.year:04d}-{valid_date.month:02d}-{valid_date.day:02d}"


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    value = text.strip()

    match = _ISO_RE.fullmatch(value)
    if match:
        year, month, day = map(int, match.groups())
        return _make_iso(year, month, day)

    match = _DMY_RE.fullmatch(value)
    if match:
        day, month, year = map(int, match.groups())
        return _make_iso(year, month, day)

    match = _FULL_MONTH_RE.fullmatch(value)
    if match:
        month_name, day_text, year_text = match.groups()
        month = _FULL_MONTHS.get(month_name.lower())
        if month is None:
            return None
        return _make_iso(int(year_text), month, int(day_text))

    match = _ABBR_MONTH_RE.fullmatch(value)
    if match:
        day_text, month_abbr, year_text = match.groups()
        month = _ABBR_MONTHS.get(month_abbr.lower())
        if month is None:
            return None
        return _make_iso(int(year_text), month, int(day_text))

    return None
