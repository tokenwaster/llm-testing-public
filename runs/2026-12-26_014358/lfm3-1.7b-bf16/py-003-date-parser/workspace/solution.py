import re
from datetime import datetime

def normalize_date(text: str) -> str | None:
    s = text.strip()
    if not s:
        return None
    
    # Collapse any internal whitespace to a single space
    s = re.sub(r'\s+', ' ', s)
    
    # 1. ISO format YYYY-MM-DD
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass
    
    # 2. day/month/year with slashes (e.g., "5/3/2024" or "05/03/2024")
    for fmt in ("%d/%m/%Y",):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    # 3. full month name day comma year (e.g., "March 5, 2024")
    for fmt in ("%B %d, %Y", "%B %e, %Y"):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    # 4. day abbreviation month year (e.g., "5 Mar 2024")
    for fmt in ("%d %b %Y",):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    return None
