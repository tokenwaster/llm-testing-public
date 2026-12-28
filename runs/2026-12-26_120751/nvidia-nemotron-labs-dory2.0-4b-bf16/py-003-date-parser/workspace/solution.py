import re
from datetime import date

MONTH_NAMES = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}

MONTH_ABBREVIATIONS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def normalize_date(text: str) -> str | None:
    text = text.strip()
    if not text:
        return None

    # 1. Already ISO: "2024-03-05"
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None

    # 2. Day/Month/Year with slashes: "05/03/2024" or "5/3/2024"
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
        except ValueError:
            return None

    # 3. Full month name: "March 5, 2024"
    m = re.fullmatch(r"([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})", text)
    if m:
        month_name = m.group(1).lower()
        if month_name not in MONTH_NAMES:
            return None
        try:
            return date(int(m.group(3)), MONTH_NAMES[month_name], int(m.group(2))).isoformat()
        except ValueError:
            return None

    # 4. 3-letter month abbreviation: "5 Mar 2024"
    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})", text)
    if m:
        month_name = m.group(2).lower()
        if month_name not in MONTH_ABBREVIATIONS:
            return None
        try:
            return date(int(m.group(3)), MONTH_ABBREVIATIONS[month_name], int(m.group(1))).isoformat()
        except ValueError:
            return None

    return None
