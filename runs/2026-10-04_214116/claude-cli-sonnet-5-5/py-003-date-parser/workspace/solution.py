import re
from datetime import date

_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
}
_ABBR = {name[:3]: num for name, num in _MONTHS.items()}

_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_SLASH = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_LONG = re.compile(r"([A-Za-z]+) (\d{1,2}), (\d{4})")
_SHORT = re.compile(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})")


def _build(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()

    m = _ISO.fullmatch(s)
    if m:
        return _build(int(m[1]), int(m[2]), int(m[3]))

    m = _SLASH.fullmatch(s)
    if m:
        return _build(int(m[3]), int(m[2]), int(m[1]))

    m = _LONG.fullmatch(s)
    if m:
        month = _MONTHS.get(m[1].lower())
        if month is None:
            return None
        return _build(int(m[3]), month, int(m[2]))

    m = _SHORT.fullmatch(s)
    if m:
        month = _ABBR.get(m[2].lower())
        if month is None:
            return None
        return _build(int(m[3]), month, int(m[1]))

    return None
