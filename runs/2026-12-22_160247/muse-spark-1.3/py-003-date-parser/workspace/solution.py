import re
from datetime import date

_MONTHS_FULL = {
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

_MONTHS_ABBR = {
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
_DMY_RE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_LONG_RE = re.compile(r"([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})")
_ABBR_RE = re.compile(r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})")


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()
    if not s:
        return None

    m = _ISO_RE.fullmatch(s)
    if m:
        try:
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            date(y, mo, d)
            return f"{y:04d}-{mo:02d}-{d:02d}"
        except ValueError:
            return None

    m = _DMY_RE.fullmatch(s)
    if m:
        try:
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            date(y, mo, d)
            return f"{y:04d}-{mo:02d}-{d:02d}"
        except ValueError:
            return None

    m = _LONG_RE.fullmatch(s)
    if m:
        month_name = m.group(1).lower()
        if month_name not in _MONTHS_FULL:
            return None
        try:
            d = int(m.group(2))
            y = int(m.group(3))
            mo = _MONTHS_FULL[month_name]
            date(y, mo, d)
            return f"{y:04d}-{mo:02d}-{d:02d}"
        except ValueError:
            return None

    m = _ABBR_RE.fullmatch(s)
    if m:
        try:
            d = int(m.group(1))
            abbr = m.group(2).lower()
            y = int(m.group(3))
            if abbr not in _MONTHS_ABBR:
                return None
            mo = _MONTHS_ABBR[abbr]
            date(y, mo, d)
            return f"{y:04d}-{mo:02d}-{d:02d}"
        except ValueError:
            return None

    return None
