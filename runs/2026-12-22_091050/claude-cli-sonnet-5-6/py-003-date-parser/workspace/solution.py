import re
from datetime import date

_MONTHS = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)
_FULL = {name: i for i, name in enumerate(_MONTHS, 1)}
_ABBR = {name[:3]: i for i, name in enumerate(_MONTHS, 1)}


def normalize_date(text: str) -> str | None:
    s = text.strip()
    if m := re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", s):
        year, month, day = map(int, m.groups())
    elif m := re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", s):
        day, month, year = map(int, m.groups())
    elif m := re.fullmatch(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})", s):
        month = _FULL.get(m[1].lower())
        day, year = int(m[2]), int(m[3])
    elif m := re.fullmatch(r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})", s):
        month = _ABBR.get(m[2].lower())
        day, year = int(m[1]), int(m[3])
    else:
        return None

    if month is None:
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
