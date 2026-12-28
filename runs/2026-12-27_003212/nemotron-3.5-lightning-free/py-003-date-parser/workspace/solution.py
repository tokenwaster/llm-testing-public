import re
from datetime import date

_MONTH_NAMES = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4,
    'may': 5, 'june': 6, 'july': 7, 'august': 8,
    'september': 9, 'october': 10, 'november': 11, 'december': 12
}
_MONTH_ABBRS = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4,
    'may': 5, 'jun': 6, 'jul': 7, 'aug': 8,
    'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
}

def normalize_date(text: str) -> str | None:
    text = text.strip()
    # 1. Already ISO YYYY-MM-DD
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', text):
        try:
            year, month, day = map(int, text.split('-'))
            date(year, month, day)
            return text
        except ValueError:
            return None
    # 2. day/month/year with slashes
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})', text)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            date(year, month, day)
            return f"{year:04d}-{month:02d}-{day:02d}"
        except ValueError:
            return None
    # 3. Full month name, day, comma, year
    m = re.fullmatch(r'([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})', text)
    if m:
        month_name = m.group(1).strip().lower()
        day = int(m.group(2))
        year = int(m.group(3))
        month_num = _MONTH_NAMES.get(month_name)
        if month_num is None:
            return None
        try:
            date(year, month_num, day)
            return f"{year:04d}-{month_num:02d}-{day:02d}"
        except ValueError:
            return None
    # 4. day, 3-letter month abbreviation, year
    m = re.fullmatch(r'(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})', text)
    if m:
        day = int(m.group(1))
        month_abbr = m.group(2).strip().lower()
        year = int(m.group(3))
        month_num = _MONTH_ABBRS.get(month_abbr)
        if month_num is None:
            return None
        try:
            date(year, month_num, day)
            return f"{year:04d}-{month_num:02d}-{day:02d}"
        except ValueError:
            return None
    return None
