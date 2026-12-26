import re
from datetime import date

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

_FULL_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
    "june": 6, "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}


def normalize_date(text: str) -> str | None:
    """Convert a date string in one of four formats to ISO YYYY-MM-DD.

    Formats:
      1. "2024-03-05"      ISO (validated, still returned)
      2. "05/03/2024"      day/month/year with slashes
      3. "March 5, 2024"   full month name, day, comma, 4-digit year
      4. "5 Mar 2024"      day, 3-letter month abbreviation, 4-digit year

    Surrounding whitespace is tolerated and month names are case-insensitive.
    Returns None if the input matches no format or is not a real calendar date.
    """
    if not isinstance(text, str):
        return None

    text = text.strip()

    # Format 1: ISO YYYY-MM-DD
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None

    # Format 2: Day/Month/Year with slashes
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
        except ValueError:
            return None

    # Format 3: Full English month name, day, comma, 4-digit year
    m = re.fullmatch(r"([A-Za-z]+) (\d{1,2}), (\d{4})", text)
    if m:
        month = _FULL_MONTHS.get(m.group(1).lower())
        if month:
            try:
                return date(int(m.group(3)), month, int(m.group(2))).isoformat()
            except ValueError:
                return None

    # Format 4: Day, 3-letter English month abbreviation, 4-digit year
    m = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", text)
    if m:
        month = _MONTHS.get(m.group(2).lower())
        if month:
            try:
                return date(int(m.group(1)), month, int(m.group(3))).isoformat()
            except ValueError:
                return None

    return None


if __name__ == "__main__":
    tests = [
        ("2024-03-05", "2024-03-05"),
        ("05/03/2024", "2024-03-05"),
        ("5/3/2024", "2024-03-05"),
        ("March 5, 2024", "2024-03-05"),
        ("5 Mar 2024", "2024-03-05"),
        ("  March 5, 2024  ", "2024-03-05"),
        ("march 5, 2024", "2024-03-05"),
        ("5 mar 2024", "2024-03-05"),
        ("31/02/2024", None),
        ("2024-02-30", None),
        ("29/02/2023", None),
        ("29/02/2024", "2024-02-29"),
        ("February 30, 2024", None),
        ("31 Feb 2024", None),
        ("Mar 5, 2024", None),
        ("5 March 2024", None),
        ("", None),
        ("not a date", None),
        ("2024-13-01", None),
        ("2024-00-01", None),
    ]

    for inp, expected in tests:
        result = normalize_date(inp)
        status = "OK" if result == expected else "FAIL"
        print(f"[{status}] normalize_date({inp!r}) = {result!r} (expected {expected!r})")
