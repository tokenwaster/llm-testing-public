import re
from datetime import date


_MONTHS = {
    name.lower(): number
    for number, name in enumerate(
        (
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December",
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
        name, day_text, year_text = match.groups()
        month = _MONTHS.get(name.lower())
        if month is None:
            return None
        day, year = int(day_text), int(year_text)
    elif match := re.fullmatch(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})", text):
        day_text, name, year_text = match.groups()
        month = _ABBREVIATIONS.get(name.lower())
        if month is None:
            return None
        day, year = int(day_text), int(year_text)
    else:
        return None

    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
