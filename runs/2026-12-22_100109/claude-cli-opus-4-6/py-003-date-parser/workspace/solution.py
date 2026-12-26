import datetime
import re

MONTHS_FULL = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}
MONTHS_ABBR = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def _valid_date(year: int, month: int, day: int) -> str | None:
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    t = text.strip()

    # Format 1: YYYY-MM-DD
    if m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", t):
        return _valid_date(int(m[1]), int(m[2]), int(m[3]))

    # Format 2: DD/MM/YYYY
    if m := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", t):
        return _valid_date(int(m[3]), int(m[2]), int(m[1]))

    # Format 3: Month D, YYYY
    if m := re.fullmatch(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", t):
        mon = MONTHS_FULL.get(m[1].lower())
        if mon:
            return _valid_date(int(m[3]), mon, int(m[2]))

    # Format 4: D Mon YYYY
    if m := re.fullmatch(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", t):
        mon = MONTHS_ABBR.get(m[2].lower())
        if mon:
            return _valid_date(int(m[3]), mon, int(m[1]))

    return None
