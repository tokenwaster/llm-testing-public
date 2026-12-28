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
_ABBREVIATIONS = {
    name[:3]: number for name, number in _MONTHS.items()
}


def normalize_date(text: str) -> str | None:
    value = text.strip()

    match = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", value)
    if match:
        year, month, day = (int(part) for part in match.groups())
        try:
            date(year, month, day)
        except ValueError:
            return None
        return value

    match = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", value)
    if match:
        day, month, year = (int(part) for part in match.groups())
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    match = re.fullmatch(
        r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})",
        value,
        flags=re.IGNORECASE,
    )
    if match:
        month_name, day_text, year_text = match.groups()
        month = _MONTHS.get(month_name.lower())
        if month is None:
            return None
        day, year = int(day_text), int(year_text)
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    match = re.fullmatch(
        r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})",
        value,
        flags=re.IGNORECASE,
    )
    if match:
        day_text, month_name, year_text = match.groups()
        month = _ABBREVIATIONS.get(month_name.lower())
        if month is None:
            return None
        day, year = int(day_text), int(year_text)
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    return None
