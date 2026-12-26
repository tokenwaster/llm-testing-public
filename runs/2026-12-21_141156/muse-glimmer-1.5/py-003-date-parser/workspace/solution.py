import re
from datetime import date


_MONTH_FULL = {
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

_MONTH_ABBR = {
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
_FULL_RE = re.compile(
    r"([A-Za-z]+)\s+(\d{1,2})\s*,\s*(\d{4})", re.IGNORECASE
)
_ABBR_RE = re.compile(
    r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})", re.IGNORECASE
)


def _make_date(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    stripped = text.strip()
    if not stripped:
        return None

    m = _ISO_RE.fullmatch(stripped)
    if m:
        year, month, day = map(int, m.groups())
        return _make_date(year, month, day)

    m = _SLASH_RE.fullmatch(stripped)
    if m:
        day, month, year = map(int, m.groups())
        return _make_date(year, month, day)

    m = _FULL_RE.fullmatch(stripped)
    if m:
        month_name, day_s, year_s = m.groups()
        month = _MONTH_FULL.get(month_name.lower())
        if month is None:
            return None
        return _make_date(int(year_s), month, int(day_s))

    m = _ABBR_RE.fullmatch(stripped)
    if m:
        day_s, month_abbr, year_s = m.groups()
        month = _MONTH_ABBR.get(month_abbr.lower())
        if month is None:
            return None
        return _make_date(int(year_s), month, int(day_s))

    return None
