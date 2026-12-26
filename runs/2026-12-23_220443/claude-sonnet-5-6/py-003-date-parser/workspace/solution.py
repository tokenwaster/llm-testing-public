from __future__ import annotations

import re
from datetime import date

_MONTHS = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)
_FULL = {name: number for number, name in enumerate(_MONTHS, start=1)}
_ABBR = {name[:3]: number for number, name in enumerate(_MONTHS, start=1)}

_ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_LONG = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_SHORT = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")


def normalize_date(text: str) -> str | None:
    text = text.strip()

    if match := _ISO.fullmatch(text):
        year, month, day = match.groups()
    elif match := _SLASH.fullmatch(text):
        day, month, year = match.groups()
    elif match := _LONG.fullmatch(text):
        name, day, year = match.groups()
        month = _FULL.get(name.lower())
    elif match := _SHORT.fullmatch(text):
        day, name, year = match.groups()
        month = _ABBR.get(name.lower())
    else:
        return None

    if month is None:
        return None

    try:
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return None
