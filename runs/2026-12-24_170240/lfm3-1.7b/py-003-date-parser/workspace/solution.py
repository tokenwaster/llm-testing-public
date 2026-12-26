import re
from datetime import date, datetime

MONTH_FULL_TO_NUM = {
    'january': 1,
    'february': 2,
    'march': 3,
    'april': 4,
    'may': 5,
    'june': 6,
    'july': 7,
    'august': 8,
    'september': 9,
    'october': 10,
    'november': 11,
    'december': 12
}

MONTH_ABBR_TO_NUM = {
    'jan': 1,
    'feb': 2,
    'mar': 3,
    'apr': 4,
    'may': 5,
    'jun': 6,
    'jul': 7,
    'aug': 8,
    'sep': 9,
    'oct': 10,
    'nov': 11,
    'dec': 12
}

def normalize_date(text: str) -> str | None:
    text = text.strip()
    
    # Format 1: ISO YYYY-MM-DD
    if re.fullmatch(r'\d{4}-[0-9]{2}-[0-9]{2}', text):
        try:
            dt = datetime.strptime(text, "%Y-%m-%d")
            return dt.isoformat()
        except ValueError:
            pass
    
    # Format 2: day/month/year with slashes (e.g., "05/03/2024" or "5/3/2024")
    if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', text):
        parts = text.split('/')
        if len(parts) == 3:
            try:
                day = int(parts[0])
                month = int(parts[1])
                year = int(parts[2])
                dt = date(year, month, day)
                return dt.isoformat()
            except ValueError:
                pass
    
    # Format 3: full English month name with comma (e.g., "March 5, 2024")
    if re.fullmatch(r'[A-Za-z]+ \d{1,2}, \d{4}', text):
        m = re.match(r'^([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})$', text, re.IGNORECASE)
        if m:
            month_name = m.group(1).strip().lower()
            day_str = m.group(2).strip()
            year_str = m.group(3).strip()
            try:
                year = int(year_str)
                day = int(day_str)
                month_num = MONTH_FULL_TO_NUM.get(month_name, None)
                if month_num is not None:
                    dt = date(year, month_num, day)
                    return dt.isoformat()
            except ValueError:
                pass
    
    # Format 4: day abbreviation (3 letters) year (e.g., "5 Mar 2024")
    if re.fullmatch(r'\d{1,2} [A-Za-z]{3} \d{4}', text):
        m = re.match(r'^(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})$', text, re.IGNORECASE)
        if m:
            day = int(m.group(1))
            month_abbr = m.group(2).strip().lower()
            year = int(m.group(3))
            month_num = MONTH_ABBR_TO_NUM.get(month_abbr, None)
            if month_num is not None:
                dt = date(year, month_num, day)
                return dt.isoformat()
    
    # No valid format
    return None
