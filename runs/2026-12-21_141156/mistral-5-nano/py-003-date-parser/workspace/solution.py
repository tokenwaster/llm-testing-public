import re
from datetime import date


_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_SLASH_RE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FULL_MONTH_RE = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_ABBR_MONTH_RE = re.compile(r"([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})")

_FULL_MONTHS = {
    name: number
    for number, name in enumerate(
        (
            "january",
            "february",
            "march",
            "april",
            "may",
            "june",
            "july",
            "august",
            "september",
            "october",
            "november",
            "december",
        ),
        start=1,
    )
}

_ABBR_MONTHS = {
    name: number
    for number, name in enumerate(
        ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"),
        start=1,
    )
}


def _to_iso(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    text = text.strip()

    match = _ISO_RE.fullmatch(text)
    if match:
        year, month, day = map(int, match.groups())
        return _to_iso(year, month, day)

    match = _SLASH_RE.fullmatch(text)
    if match:
        day, month, year = map(int, match.groups())
        return _to_iso(year, month, day)

    match = _FULL_MONTH_RE.fullmatch(text)
    if match:
        month_name, day, year = match.groups()
        month = _FULL_MONTHS.get(month_name.casefold())
        if month is None:
            return None
        return _to_iso(int(year), month, int(day))

    match = _ABBR_MONTH_RE.fullmatch(text)
    if match:
        day, month_name, year = match.groups()
        month = _ABBR_MONTHS.get(month_name.casefold())
        if month is None:
            return None
        return _to_iso(int(year), month, int(day))

    return None
