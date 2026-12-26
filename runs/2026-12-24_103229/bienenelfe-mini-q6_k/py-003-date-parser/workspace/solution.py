import re
from datetime import date

def normalize_date(text: str) -> str | None:
    cleaned = text.strip()

    # 1. ISO format
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", cleaned):
        try:
            year = int(cleaned[0:4])
            month = int(cleaned[5:7])
            day = int(cleaned[8:10])
            d = date(year, month, day)
            return d.isoformat()
        except (ValueError, IndexError, OverflowError):
            return None

    # 2. slash format
    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", cleaned):
        parts = cleaned.split('/')
        try:
            day = int(parts[0])
            month = int(parts[1])
            year = int(parts[2])
            d = date(year, month, day)
            return f"{year:04d}-{month:02d}-{day:02d}"
        except (ValueError, OverflowError, IndexError):
            return None

    # 3. full English month name
    full_month_names = (
        "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december"
    )
    m = re.fullmatch(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", cleaned, re.IGNORECASE)
    if m:
        month_name = m.group(1).lower()
        if month_name not in full_month_names:
            return None
        day = int(m.group(2))
        year = int(m.group(3))
        try:
            month_num = full_month_names.index(month_name) + 1
            d = date(year, month_num, day)
            return d.isoformat()
        except (ValueError, IndexError, OverflowError):
            return None

    # 4. abbreviated English month name
    abbr_names = ("jan", "feb", "mar", "apr", "may", "jun",
                  "jul", "aug", "sep", "oct", "nov", "dec")
    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})", cleaned, re.IGNORECASE)
    if m:
        day = int(m.group(1))
        abbr = m.group(2).lower()
        year = int(m.group(3))
        if abbr not in abbr_names:
            return None
        month_map = {
            "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
            "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
        }
        month_num = month_map[abbr]
        try:
            d = date(year, month_num, day)
            return d.isoformat()
        except (ValueError, OverflowError):
            return None

    return None
