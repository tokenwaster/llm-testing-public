import re
from datetime import date


def normalize_date(text: str) -> str | None:
    text = text.strip()

    patterns = (
        (r"(\d{4})-(\d{2})-(\d{2})", "iso"),
        (r"(\d{1,2})/(\d{1,2})/(\d{4})", "slash"),
        (
            r"([A-Za-z]+) (\d{1,2}), (\d{4})",
            "full",
        ),
        (r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", "abbr"),
    )

    months = {
        "january": 1, "february": 2, "march": 3, "april": 4,
        "may": 5, "june": 6, "july": 7, "august": 8,
        "september": 9, "october": 10, "november": 11, "december": 12,
    }

    for pattern, kind in patterns:
        match = re.fullmatch(pattern, text, re.IGNORECASE)
        if not match:
            continue

        parts = match.groups()
        if kind == "iso":
            year, month, day = map(int, parts)
        elif kind == "slash":
            day, month, year = map(int, parts)
        elif kind == "full":
            month_name, day_text, year_text = parts
            month = months.get(month_name.lower(), 0)
            day, year = int(day_text), int(year_text)
        else:
            day_text, month_name, year_text = parts
            month = months.get(month_name.lower(), 0)
            day, year = int(day_text), int(year_text)

        try:
            return date(year, month, day).isoformat()
        except ValueError:
            return None

    return None
