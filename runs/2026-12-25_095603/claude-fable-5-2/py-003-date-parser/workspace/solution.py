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

# 1. ISO: 2024-03-05
_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
# 2. D/M/Y: 05/03/2024 or 5/3/2024
_DMY_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
# 3. Full month name: March 5, 2024
_LONG_RE = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")
# 4. Abbreviated month: 5 Mar 2024
_ABBR_RE = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")


def _build(year: int, month: int, day: int) -> "str | None":
    try:
        d = date(year, month, day)
    except ValueError:
        return None
    return "%04d-%02d-%02d" % (d.year, d.month, d.day)


def normalize_date(text: str) -> "str | None":
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    m = _ISO_RE.fullmatch(s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = _DMY_RE.fullmatch(s)
    if m:
        return _build(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    m = _LONG_RE.fullmatch(s)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month is None:
            return None
        return _build(int(m.group(3)), month, int(m.group(2)))

    m = _ABBR_RE.fullmatch(s)
    if m:
        month = _ABBR_MONTHS.get(m.group(2).lower())
        if month is None:
            return None
        return _build(int(m.group(3)), month, int(m.group(1)))

    return None
