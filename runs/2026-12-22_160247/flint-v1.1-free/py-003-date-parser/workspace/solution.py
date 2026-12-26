import re
from datetime import date

MONTHS = {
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

ABBREVS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}

def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()
    if not s:
        return None

    # ISO format: YYYY-MM-DD
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        y, mo, d = map(int, m.groups())
        try:
            date(y, mo, d)
        except ValueError:
            return None
        return s

    # Day/month/year with slashes
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})', s)
    if m:
        d = int(m.group(1))
        mo = int(m.group(2))
        y = int(m.group(3))
        try:
            date(y, mo, d)
        except ValueError:
            return None
        return f"{y:04d}-{mo:02d}-{d:02d}"

    # Full month name: Month D, YYYY
    m = re.fullmatch(r'([A-Za-z]+) (\d{1,2}), (\d{4})', s)
    if m:
        month_name = m.group(1).lower()
        if month_name not in MONTHS:
            return None
        d = int(m.group(2))
        y = int(m.group(3))
        mo = MONTHS[month_name]
        try:
            date(y, mo, d)
        except ValueError:
            return None
        return f"{y:04d}-{mo:02d}-{d:02d}"

    # Day, abbreviated month, YYYY: D Mon YYYY
    m = re.fullmatch(r'(\d{1,2}) ([A-Za-z]{3}) (\d{4})', s)
    if m:
        d = int(m.group(1))
        abbr = m.group(2).lower()
        if abbr not in ABBREVS:
            return None
        y = int(m.group(3))
        mo = ABBREVS[abbr]
        try:
            date(y, mo, d)
        except ValueError:
            return None
        return f"{y:04d}-{mo:02d}-{d:02d}"

    return None
