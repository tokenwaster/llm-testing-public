import re
from datetime import date

def normalize_date(text: str) -> str | None:
    s = text.strip()
    if not s:
        return None

    # Format 1: ISO date
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        parts = s.split("-")
        try:
            year = int(parts[0])
            month = int(parts[1])
            day = int(parts[2])
            date(year, month, day)
        except (ValueError, OverflowError):
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    # Format 2: day/month/year with slashes
    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", s):
        parts = s.split("/")
        try:
            day = int(parts[0])
            month = int(parts[1])
            year = int(parts[2])
            date(year, month, day)
        except (ValueError, OverflowError):
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    # Format 3: "March 5, 2024"
    m = re.fullmatch(r'([A-Za-z]+)\s+(\d+),\s+(\d{4})', s)
    if m:
        months = {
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
        key = m.group(1).lower()
        if key in months:
            month = months[key]
            day = int(m.group(2))
            year = int(m.group(3))
            try:
                date(year, month, day)
            except ValueError:
                return None
            return f"{year:04d}-{month:02d}-{day:02d}"
        return None

    # Format 4: "5 Mar 2024"
    m = re.fullmatch(r'(\d+)\s+([A-Za-z]+)\s+(\d{4})', s)
    if m:
        abbreviations = {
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
        key = m.group(2).lower()
        if key not in abbreviations:
            return None
        month = abbreviations[key]
        day = int(m.group(1))
        year = int(m.group(3))
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    return None
