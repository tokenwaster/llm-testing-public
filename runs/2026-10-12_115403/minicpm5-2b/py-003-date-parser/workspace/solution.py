import re
import datetime
import calendar

def normalize_date(text: str) -> str | None:
    s = text.strip()
    
    # ISO format already, must be a real date
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s):
        try:
            datetime.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
        except ValueError:
            pass
        else:
            return s

    # day/month/year with slashes (e.g., 05/03/2024)
    if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', s):
        parts = s.split('/')
        try:
            day = int(parts[0])
            month = int(parts[1])
            year = int(parts[2])
        except ValueError:
            pass
        else:
            try:
                datetime.date(year, month, day)
            except ValueError:
                pass
            else:
                return f"{year:04d}-{month:02d}-{day:02d}"
    
    # full English month name with comma and year (e.g., March 5, 2024)
    pattern3 = re.compile(
        r'^\s*(?P<month>January|February|March|April|May|June|July|August|September|October|November|December)\b\s+(?P<day>\d{1,2}),\s+(?P<year>\d{4})\s*$',
        re.IGNORECASE
    )
    match3 = pattern3.match(s)
    if match3:
        try:
            day = int(match3.group('day'))
            year = int(match3.group('year'))
            month_name = match3.group('month')
            # full name → number mapping
            names_lower = [v.lower() for v in calendar.month_name.values()]
            name_to_num = {names_lower[i]: i + 1 for i in range(len(names_lower))}
            month = name_to_num[month_name.lower()]
        except ValueError:
            pass
        else:
            try:
                datetime.date(year, month, day)
            except ValueError:
                pass
            else:
                return f"{year:04d}-{month:02d}-{day:02d}"
    
    # abbreviation format (e.g., 5 Mar 2024) – three-letter abbreviations only
    pattern4 = re.compile(
        r'^\s*(\d+)\s+(?P<month>Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b\s+(?P<year>\d{4})\s*$',
        re.IGNORECASE
    )
    match4 = pattern4.match(s)
    if match4:
        try:
            day_str = match4.group(1)
            year = int(match4.group('year'))
            month_abbr = match4.group('month')
            # abbreviation → number mapping
            abbrev_map = {calendar.month_abbr[i]: i + 1 for i in range(13)}
            day = int(day_str)
            month = abbrev_map[month_abbr.lower()]
        except ValueError:
            pass
        else:
            try:
                datetime.date(year, month, day)
            except ValueError:
                pass
            else:
                return f"{year:04d}-{month:02d}-{day:02d}"
    
    # If we get here without returning, the string did not match any format.
    return None


# Test cases to demonstrate correctness (not part of solution, but kept for sanity)
if __name__ == "__main__":
    tests = [
        ("2024-03-05", "2024-03-05"),
        (" 2024-03-05 ", "2024-03-05"),
        ("05/03/2024", "2024-03-05"),
        ("5/3/2024", "2024-03-05"),
        ("March 5, 2024", "2024-03-05"),
        ("5 Mar 2024", "2024-03-05"),
        ("31/02/2024", None),
        ("invalid", None),
    ]
    for inp, expected in tests:
        result = normalize_date(inp)
        print(f"{inp!r:20} -> {result!r}")
