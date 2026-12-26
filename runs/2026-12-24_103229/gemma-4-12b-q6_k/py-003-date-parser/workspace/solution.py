import datetime
import re

def normalize_date(text: str) -> str | None:
    """
    Converts a date string in one of four specific formats to ISO YYYY-MM-DD.
    
    Formats supported:
    1. "YYYY-MM-DD"
    2. "D/M/YYYY" or "DD/MM/YYYY"
    3. "Month D, YYYY"
    4. "D Mon YYYY"
    
    Returns:
        The normalized date string in YYYY-MM-DD format, or None if the input 
        is invalid or not a real calendar date.
    """
    text = text.strip()
    
    # Try Format 1: YYYY-MM-DD
    try:
        return datetime.datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        pass
        
    # Try Format 2: D/M/YYYY
    try:
        return datetime.datetime.strptime(text, "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        pass

    # Prepare for formats 3 and 4 which require case-insensitive month handling.
    # We normalize month names to their standard title-case versions.
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    months_short = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]
    
    # Using word boundaries (\b) ensures we don't replace substrings within words.
    # This handles "march", "MARCH", "mArCh", etc., and leaves them as "March".
    processed_text = text
    for m in months:
        processed_text = re.sub(rf"\b{re.escape(m)}\b", m, processed_text, flags=re.IGNORECASE)
    for m in months_short:
        processed_text = re.sub(rf"\b{re.escape(m)}\b", m, processed_text, flags=re.IGNORECASE)
        
    # Try Format 3: Month D, YYYY (e.g., "March 5, 2024")
    try:
        return datetime.datetime.strptime(processed_text, "%B %d, %Y").strftime("%Y-%m-%d")
    except ValueError:
        pass
        
    # Try Format 4: D Mon YYYY (e.g., "5 Mar 2024")
    try:
        return datetime.datetime.strptime(processed_text, "%d %b %Y").strftime("%Y-%m-%d")
    except ValueError:
        pass
        
    return None
