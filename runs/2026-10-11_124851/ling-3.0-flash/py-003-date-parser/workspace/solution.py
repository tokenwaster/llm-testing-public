import re
import datetime

def normalize_date(text: str) -> str | None:
    text = text.strip()

    # Format 1: ISO YYYY-MM-DD (strict two-digit month and day)
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', text)
    if m:
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return datetime.date(year, month, day).isoformat()
        except ValueError:
            return None

    # Format 2: DD/MM/YYYY or D/M/YYYY
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})', text)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return datetime.date(year, month, day).isoformat()
        except ValueError:
            return None

    # Format 3: MonthName day, year
    MONTHS_FULL = {
        "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
        "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12
    }
    m = re.fullmatch(r'([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})', text)
    if m:
        month_name = m.group(1).lower()
        if month_name not in MONTHS_FULL:
            return None
        month = MONTHS_FULL[month_name]
        day = int(m.group(2))
        year = int(m.group(3))
        try:
            return datetime.date(year, month, day).isoformat()
        except ValueError:
            return None

    # Format 4: day MonAbbr year
    MONTHS_ABBR = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }
    m = re.fullmatch(r'(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})', text)
    if m:
        abbr = m.group(2).lower()
        if abbr not in MONTHS_ABBR:
            return None
        month = MONTHS_ABBR[abbr]
        day = int(m.group(1))
        year = int(m.group(3))
        try:
            return datetime.date(year, month, day).isoformat()
        except ValueError:
            return None

    return None
