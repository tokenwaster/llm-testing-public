import re
from datetime import date


def normalize_date(text: str) -> str | None:
    """Convert a date string in one of four supported formats to ISO YYYY-MM-DD.

    Supported formats:
      1. "2024-03-05"            ISO (validated, returned as-is)
      2. "05/03/2024"            day/month/year with slashes
      3. "March 5, 2024"         full English month name, day, comma, year
      4. "5 Mar 2024"            day, 3-letter month abbreviation, year

    Returns the ISO string on success, or None if the input matches none of the
    formats or is not a real calendar date.
    """
    if not isinstance(text, str):
        return None

    s = text.strip()

    # Format 1: YYYY-MM-DD (already ISO; validate zero-padded form)
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    # Format 2: DD/MM/YYYY (slashes, padding optional)
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})', s)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    # Format 3: full English month name, day, comma, year
    m = re.fullmatch(r'([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})', s)
    if m and m.group(1).lower() in FULL_MONTHS:
        month = FULL_MONTHS[m.group(1).lower()]
        day, year = int(m.group(2)), int(m.group(3))
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    # Format 4: day, 3-letter month abbreviation, year
    m = re.fullmatch(r'(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})', s)
    if m and m.group(2).lower() in ABBREV_MONTHS:
        month = ABBREV_MONTHS[m.group(2).lower()]
        day, year = int(m.group(1)), int(m.group(3))
        try:
            date(year, month, day)
        except ValueError:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    return None


# Month name -> number mappings (lowercase keys for case-insensitive matching).
FULL_MONTHS = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
    'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11,
    'december': 12,
}

ABBREV_MONTHS = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
}
