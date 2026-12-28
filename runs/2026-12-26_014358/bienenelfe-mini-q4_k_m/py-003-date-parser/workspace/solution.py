import re
from datetime import date

def normalize_date(text: str) -> str | None:
    s = text.strip()
    full_months = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    abbrev_months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    full_map = {m.lower(): i + 1 for i, m in enumerate(full_months)}
    abbr_map = {m.lower(): i + 1 for i, m in enumerate(abbrev_months)}

    # Format 1: YYYY-MM-DD
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s):
        try:
            year = int(s[0:4])
            month = int(s[5:7])
            day = int(s[8:10])
            date(year, month, day)
            return f"{year:04d}-{month:02d}-{day:02d}"
        except (ValueError, IndexError):
            return None

    # Format 2: DD/MM/YYYY
    if re.fullmatch(r'\d+/\d+/\d{4}', s):
        parts = s.split('/')
        if len(parts) != 3:
            return None
        try:
            day = int(parts[0])
            month = int(parts[1])
            year = int(parts[2])
            date(year, month, day)
            return f"{year:04d}-{month:02d}-{day:02d}"
        except (ValueError, IndexError):
            return None

    # Format 3: "March 5, 2024"
    m = re.fullmatch(r'([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})', s, re.IGNORECASE)
    if m:
        month_name = m.group(1)
        if month_name.lower() in full_map:
            month = full_map[month_name.lower()]
            day = int(m.group(2))
            year = int(m.group(3))
            try:
                date(year, month, day)
                return f"{year:04d}-{month:02d}-{day:02d}"
            except ValueError:
                return None
        return None

    # Format 4: "5 Mar 2024"
    m = re.fullmatch(r'(\d+)\s+([A-Za-z]+)\s+(\d{4})', s, re.IGNORECASE)
    if m:
        day = int(m.group(1))
        month_abbr = m.group(2).lower()
        if month_abbr not in abbr_map:
            return None
        month = abbr_map[month_abbr]
        year = int(m.group(3))
        try:
            date(year, month, day)
            return f"{year:04d}-{month:02d}-{day:02d}"
        except ValueError:
            return None

    return None
