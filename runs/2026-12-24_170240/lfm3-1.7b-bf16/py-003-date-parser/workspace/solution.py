from datetime import datetime

def normalize_date(text: str) -> str | None:
    """
    Convert a date string in one of the following formats to ISO YYYY-MM-DD:

    1. "YYYY-MM-DD" (already ISO, validate it)
    2. "DD/MM/YYYY" (day/month/year with slashes, zero‑padded or not)
    3. "Month D, YYYY" (full English month name, day, comma, year)
    4. "D Mon YYYY"   (day, three‑letter month abbreviation, year)

    Surrounding whitespace is tolerated.
    Month names/abbreviations are case‑insensitive.
    Returns None for anything that does not match a real calendar date.
    """
    s = text.strip()

    # 1. ISO format YYYY-MM-DD
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
        return dt.date().isoformat()
    except ValueError:
        pass

    # 2. Slash day/month/year d/m/Y (allow spaces around parts)
    if '/' in s:
        parts = s.split('/')
        if len(parts) == 3:
            try:
                day = int(parts[0].strip())
                month = int(parts[1].strip())
                year = int(parts[2].strip())
                dt = datetime(year, month, day)
                return dt.date().isoformat()
            except ValueError:
                pass

    # 3. Full month name with comma "Month D, YYYY"
    if ',' in s:
        try:
            dt = datetime.strptime(s, "%B %d, %Y")
            return dt.date().isoformat()
        except ValueError:
            pass

    # 4. Day abbreviation without comma "D Mon YYYY"
    try:
        dt = datetime.strptime(s, "%d %b %Y")
        return dt.date().isoformat()
    except ValueError:
        pass

    return None
