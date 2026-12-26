import re
from datetime import date


_MONTHS = {
    name: i
    for i, name in enumerate(
        (
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november", "december",
        ),
        start=1,
    )
}
_ABBREVIATIONS = {name[:3]: number for name, number in _MONTHS.items()}


def normalize_date(text: str) -> str | None:
    text = text.strip()

    if match := re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", text):
        year, month, day = map(int, match.groups())
    elif match := re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", text):
        day, month, year = map(int, match.groups())
    elif match := re.fullmatch(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})", text):
        month = _MONTHS.get(match[1].lower())
        if month is None:
            return None
        day, year = int(match[2]), int(match[3])
    elif match := re.fullmatch(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})", text):
        month = _ABBREVIATIONS.get(match[2].lower())
        if month is None:
            return None
        day, year = int(match[1]), int(match[3])
    else:
        return None

    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
