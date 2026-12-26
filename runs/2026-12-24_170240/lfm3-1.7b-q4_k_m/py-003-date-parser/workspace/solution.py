from datetime import datetime

def normalize_date(text: str) -> str | None:
    """
    Convert a date string in one of four formats to ISO YYYY-MM-DD.
    
    Supported input formats (case-insensitive for month names/abbreviations):
      - "YYYY-MM-DD" (ISO)
      - "DD/MM/YYYY" or "D/M/Y"
      - "Month Day, Year" e.g., "March 5, 2024"
      - "Day Mon YYYY" e.g., "5 Mar 2024"
    
    Returns the ISO date string if it is a valid calendar date,
    otherwise returns None.
    """
    s = text.strip()
    if not s:
        return None
    
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%B %d, %Y", "%d %b %Y"):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
    
    return None
