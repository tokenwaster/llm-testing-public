import re
from datetime import date


_MONTHS = {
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
_MONTH_ABBREVIATIONS = {name[:3]: number for name, number in _MONTHS.items()}


def _make_iso(year: str, month: str | int, day: str) -> str | None:
    try:
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    value = text.strip()

    match = re.fullmatch(
        r"([0-9]{4})-([0-9]{2})-([0-9]{2})", value
    )
    if match:
        year, month, day = match.groups()
        return _make_iso(year, month, day)

    match = re.fullmatch(
        r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", value
    )
    if match:
        day, month, year = match.groups()
        return _make_iso(year, month, day)

    match = re.fullmatch(
        r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})", value
    )
    if match:
        month_name, day, year = match.groups()
        month = _MONTHS.get(month_name.lower())
        if month is None:
            return None
        return _make_iso(year, month, day)

    match = re.fullmatch(
        r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})", value
    )
    if match:
        day, month_name, year = match.groups()
        month = _MONTH_ABBREVIATIONS.get(month_name.lower())
        if month is None:
            return None
        return _make_iso(year, month, day)

    return None
