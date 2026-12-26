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


def _build(year: int, month: "int | None", day: int) -> "str | None":
    if month is None:
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> "str | None":
    """Convert a date string in a supported format to ISO YYYY-MM-DD, or None."""
    if not isinstance(text, str):
        return None
    s = text.strip()

    m = _ISO_RE.fullmatch(s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = _SLASH_RE.fullmatch(s)
    if m:
        return _build(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    m = _LONG_RE.fullmatch(s)
    if m:
        month = _FULL.get(m.group(1).lower())
        return _build(int(m.group(3)), month, int(m.group(2)))

    m = _SHORT_RE.fullmatch(s)
    if m:
        month = _ABBR.get(m.group(2).lower())
        return _build(int(m.group(3)), month, int(m.group(1)))

    return None
