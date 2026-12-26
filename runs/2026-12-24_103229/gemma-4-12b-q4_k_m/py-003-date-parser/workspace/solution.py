from datetime import datetime

def normalize_date(text: str) -> str | None:
    """
    Normalizes a date string from one of four specific formats to ISO YYYY-MM-DD.
    
    Formats:
    1. "2024-03-05" (ISO)
    2. "05/03/2024" (d/m/Y)
    3. "March 5, 2024" (Month d, Y)
    4. "5 Mar 2024" (d Mon Y)
    """
    # Remove surrounding whitespace.
    text = text.strip()
    
    # Define the allowed formats for datetime.strptime.
    # %Y-%m-%d handles 2024-03-05.
    # %d/%m/%Y handles 5/3/2024 or 05/03/2024.
    # %B %d, %Y handles March 5, 2024.
    # %d %b %Y handles 5 Mar 2024.
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%B %d, %Y", "%d %b %Y"]
    
    # Try to parse the original string against the formats.
    for fmt in formats:
        try:
            dt = datetime.strptime(text, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
            
    # If the original string fails, try a title-cased version to handle
    # case-insensitive month names (e.g., "march" -> "March", "MARCH" -> "March").
    # This doesn't affect numerical values or punctuation.
    text_title = text.title()
    for fmt in formats:
        try:
            dt = datetime.strptime(text_title, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
            
    return None
