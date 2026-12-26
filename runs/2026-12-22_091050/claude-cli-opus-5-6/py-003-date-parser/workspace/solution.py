import re
from datetime import date

_MONTHS = [
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
]
_FULL = {name: i for i, name in enumerate(_MONTHS, 1)}
_ABBR = {name[:3]: i for i, name in enumerate(_MONTHS, 1)}

_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_LONG_RE = re.compile(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})")
_SHORT_RE = re.compile(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})")


def normalize_date(text: str) -> str | None:
    """Convert a supported date string to ISO YYYY-MM-DD, or None if invalid."""
    if not isinstance(text, str):
        return None
    s = text.strip()

    if m := _ISO_RE.fullmatch(s):
        year, month, day = m[1], int(m[2]), m[3]
    elif m := _SLASH_RE.fullmatch(s):
        day, month, year = m[1], int(m[2]), m[3]
    elif m := _LONG_RE.fullmatch(s):
        month, day, year = _FULL.get(m[1].lower()), m[2], m[3]
    elif m := _SHORT_RE.fullmatch(s):
        day, month, year = m[1], _ABBR.get(m[2].lower()), m[3]
    else:
        return None

    if month is None:
        return None

    try:
        return date(int(year), month, int(day)).isoformat()
    except ValueError:
        return None
