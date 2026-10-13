import re
from datetime import datetime

_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
    "june": 6, "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}

_ABBREVS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5,
    "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10,
    "nov": 11, "dec": 12,
}


def normalize_date(text: str) -> str | None:
    """Convert a date string to ISO 'YYYY-MM-DD', or None if it is invalid.

    Supported formats:
      1. "2024-03-05"      -- ISO (validated)
      2. "05/03/2024"      -- day/month/year, slashes
      3. "March 5, 2024"   -- full month name
      4. "5 Mar 2024"      -- abbreviated month name
    """
    if not isinstance(text, str):
        return None

    text = text.strip()

    # 1) ISO: YYYY-MM-DD
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%Y-%m-%d")
        except ValueError:
            return None

    # 2) DD/MM/YYYY
    m = re.fullmatch(r"(\d{1,4})/(\d{1,4})/(\d{4})", text)
    if m:
        try:
            return datetime(int(m.group(2)), int(m.group(1)), int(m.group(3))).strftime("%Y-%m-%d")
        except ValueError:
            return None

    # 3) "Month DD, YYYY"
    m = re.fullmatch(r"([A-Za-z]+)\s+(\d{1,4}),\s*(\d{4})", text)
    if m:
        month = _MONTHS.get(m.group(1).lower())
        if month:
            try:
                return datetime(int(m.group(3)), month, int(m.group(2))).strftime("%Y-%m-%d")
            except ValueError:
                return None

    # 4) "DD Abb YYYY"
    m = re.fullmatch(r"(\d{1,4})\s+([A-Za-z]{3,})\s+(\d{4})", text)
    if m:
        month = _ABBREVS.get(m.group(2).lower())
        if month:
            try:
                return datetime(int(m.group(3)), month, int(m.group(1))).strftime("%Y-%m-%d")
            except ValueError:
                return None

    return None


if __name__ == "__main__":
    cases = [
        ("2024-03-05", "2024-03-05"),
        ("05/03/2024", "2024-03-05"),
        ("5/3/2024", "2024-03-05"),
        ("March 5, 2024", "2024-03-05"),
        ("5 Mar 2024", "2024-03-05"),
        ("  2024-03-05  ", "2024-03-05"),
        ("march 5, 2024", "2024-03-05"),
        ("5 MAR 2024", "2024-03-05"),
        ("31/02/2024", None),
        ("2024-13-05", None),
        ("foo", None),
    ]
    for src, expected in cases:
        got = normalize_date(src)
        assert got == expected, f"{src!r} -> {got!r}, expected {expected!r}"
    print("All tests passed.")
