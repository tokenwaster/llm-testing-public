import re
from datetime import datetime


def normalize_date(text: str) -> str | None:
    text = text.strip()

    # Format 1: YYYY-MM-DD (zero-padded)
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', text)
    if m:
        try:
            dt = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    # Format 2: D/M/YYYY or DD/MM/YYYY (day/month/year)
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})', text)
    if m:
        try:
            dt = datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    # Format 3: Month DD, YYYY (full month name)
    m = re.fullmatch(r'([A-Za-z]+)\s+(\d{1,2})\s*,\s*(\d{4})', text)
    if m:
        try:
            month = datetime.strptime(m.group(1), '%B').month
            dt = datetime(int(m.group(3)), month, int(m.group(2)))
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    # Format 4: DD Mon YYYY (3-letter month abbreviation)
    m = re.fullmatch(r'(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})', text)
    if m:
        try:
            month = datetime.strptime(m.group(2), '%b').month
            dt = datetime(int(m.group(3)), month, int(m.group(1)))
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    return None
