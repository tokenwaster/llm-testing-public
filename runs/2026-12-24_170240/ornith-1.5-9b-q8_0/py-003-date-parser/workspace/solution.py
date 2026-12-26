import re
from datetime import datetime

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}

ABBREVS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

_ISO_RE = re.compile(r"^\s*(\d{4})-(\d{2})-(\d{2})\s*$")
_SLASH_RE = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$")
_FULL_MONTH_RE = re.compile(r"^\s*([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})\s*$")
_ABBREV_MONTH_RE = re.compile(r"^\s*(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})\s*$")


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None

    text = text.strip()
    if not text:
        return None

    # Format 1: ISO "2024-03-05"
    m = _ISO_RE.match(text)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None

    # Format 2: DD/MM/YYYY e.g. "05/03/2024"
    m = _SLASH_RE.match(text)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None

    # Format 3: "March 5, 2024"
    m = _FULL_MONTH_RE.match(text)
    if m:
        month = MONTHS.get(m.group(1).lower())
        if month is not None:
            try:
                return datetime(int(m.group(3)), month, int(m.group(2))).isoformat()
            except ValueError:
                return None

    # Format 4: "5 Mar 2024"
    m = _ABBREV_MONTH_RE.match(text)
    if m:
        month = ABBREVS.get(m.group(2).lower())
        if month is not None:
            try:
                return datetime(int(m.group(3)), month, int(m.group(1))).isoformat()
            except ValueError:
                return None

    return None
