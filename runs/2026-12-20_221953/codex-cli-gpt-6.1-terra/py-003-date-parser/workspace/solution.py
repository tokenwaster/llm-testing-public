import re
from datetime import date


_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}
_ABBREVIATIONS = {name[:3]: number for name, number in _MONTHS.items()}


def normalize_date(text: str) -> str | None:
    text = text.strip()

    match = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", text)
    if match:
        year, month, day = map(int, match.groups())
    else:
        match = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", text)
        if match:
            day, month, year = map(int, match.groups())
        else:
            match = re.fullmatch(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})", text)
            if match:
                name, day, year = match.groups()
                month = _MONTHS.get(name.lower())
                day, year = int(day), int(year)
            else:
                match = re.fullmatch(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})", text)
                if not match:
                    return None
                day, name, year = match.groups()
                month = _ABBREVIATIONS.get(name.lower())
                day, year = int(day), int(year)

    if month is None:
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
