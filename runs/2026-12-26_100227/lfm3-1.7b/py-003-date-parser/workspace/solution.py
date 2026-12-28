import re
from datetime import datetime

def normalize_date(text: str) -> str | None:
    s = text.strip()
    if not s:
        return None
    
    # 1. ISO format YYYY-MM-DD
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass
    
    # 2. Day/month/year with slashes: DD/MM/YYYY or D/M/YYYY
    for fmt in ("%d/%m/%Y",):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    # 3. Full month name with comma: "March 5, 2024"
    m = re.fullmatch(r"([A-Za-z]+) \d{1,2}(?:,\s*)(\d{4})", s)
    if m:
        month_name = m.group(1).title()
        day_str = m.group(2)
        year = m.group(3)
        try:
            dt = datetime.strptime(f"{month_name} {int(day_str)}, {year}", "%B %d, %Y")
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    # 4. Day abbreviation: "5 Mar 2024"
    m2 = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", s)
    if m2:
        day_str = m2.group(1)
        month_abbr = m2.group(2).capitalize()
        year = m2.group(3)
        try:
            dt = datetime.strptime(f"{day_str} {month_abbr} {year}", "%d %b %Y")
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    return None
