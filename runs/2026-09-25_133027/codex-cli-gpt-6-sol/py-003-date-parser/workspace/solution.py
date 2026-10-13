import re
from datetime import date


_MONTHS = {
    name: number
    for number, name in enumerate(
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
    elif match := re.fullmatch(
        r"([A-Za-z]+)\s+([0-9]{1,2}),\s+([0-9]{4})", text
    ):
        month_name, day_text, year_text = match.groups()
        month = _MONTHS.get(month_name.lower())
        day, year = int(day_text), int(year_text)
    elif match := re.fullmatch(
        r"([0-9]{1,2})\s+([A-Za-z]{3})\s+([0-9]{4})", text
    ):
        day_text, month_name, year_text = match.groups()
        day, year = int(day_text), int(year_text)
        month = _ABBREVIATIONS.get(month_name.lower())
    else:
        return None

    if month is None:
        return None

    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
