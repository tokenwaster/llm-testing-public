import re
from datetime import date

_MONTHS_FULL = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}
_MONTHS_ABBR = {name[:3]: num for name, num in _MONTHS_FULL.items()}

_ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_ABBR = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")


def _to_iso(year: int, month: int, day: int) -> str | None:
    try:
        d = date(year, month, day)
    except ValueError:
        return None
    return d.isoformat()


def normalize_date(text: str) -> str | None:
    s = text.strip()

    if m := _ISO.fullmatch(s):
        return _to_iso(int(m[1]), int(m[2]), int(m[3]))

    if m := _SLASH.fullmatch(s):
        return _to_iso(int(m[3]), int(m[2]), int(m[1]))

    if m := _FULL.fullmatch(s):
        month = _MONTHS_FULL.get(m[1].lower())
        if month is None:
            return None
        return _to_iso(int(m[3]), month, int(m[2]))

    if m := _ABBR.fullmatch(s):
        month = _MONTHS_ABBR.get(m[2].lower())
        if month is None:
            return None
        return _to_iso(int(m[3]), month, int(m[1]))

    return None
