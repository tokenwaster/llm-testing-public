import re
import datetime

def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()
    if not s:
        return None

    # 1. ISO YYYY-MM-DD
    iso_re = re.compile(r'^(\d{4})-(\d{2})-(\d{2})$')
    m = iso_re.match(s)
    if m:
        try:
            dt = datetime.datetime.strptime(s, '%Y-%m-%d')
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    # 2. day/month/year with slashes
    slash_re = re.compile(r'^(\d{1,2})/(\d{1,2})/(\d{4})$')
    m = slash_re.match(s)
    if m:
        day, month, year = m.groups()
        try:
            dt = datetime.datetime.strptime(f'{day}/{month}/{year}', '%d/%m/%Y')
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    # 3. "Month 5, 2024" full month name
    month_full_re = re.compile(r'^([A-Za-z]+) (\d{1,2}), (\d{4})$', re.IGNORECASE)
    m = month_full_re.match(s)
    if m:
        month_name, day, year = m.groups()
        # ensure full month name
        try:
            dt = datetime.datetime.strptime(f'{month_name} {day}, {year}', '%B %d, %Y')
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    # 4. "5 Mar 2024" day abbrev year
    abbrev_re = re.compile(r'^(\d{1,2}) ([A-Za-z]{3}) (\d{4})$', re.IGNORECASE)
    m = abbrev_re.match(s)
    if m:
        day, mon_abbr, year = m.groups()
        try:
            dt = datetime.datetime.strptime(f'{day} {mon_abbr} {year}', '%d %b %Y')
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return None

    return None
