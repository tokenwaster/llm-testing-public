import re
from datetime import date


_MONTH_NAMES = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)
_FULL_MONTHS = {name: i for i, name in enumerate(_MONTH_NAMES, 1)}
_SHORT_MONTHS = {name[:3]: i for name, i in _FULL_MONTHS.items()}


def normalize_date(text: str) -> str | None:
    text = text.strip()

    if match := re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", text):
        year, month, day = map(int, match.groups())
    elif match := re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", text):
        day, month, year = map(int, match.groups())
    elif match := re.fullmatch(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})", text):
        month = _FULL_MONTHS.get(match[1].lower(), 0)
        day, year = int(match[2]), int(match[3])
    elif match := re.fullmatch(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})", text):
        day, year = int(match[1]), int(match[3])
        month = _SHORT_MONTHS.get(match[2].lower(), 0)
    else:
        return None

    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
