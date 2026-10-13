import re
from datetime import date


def normalize_date(text: str) -> str | None:
    text = text.strip()

    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if match:
        year, month, day = map(int, match.groups())
    else:
        match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text)
        if match:
            day, month, year = map(int, match.groups())
        else:
            match = re.fullmatch(
                r"([A-Za-z]+) (\d{1,2}), (\d{4})", text
            )
            if match:
                month_name, day_text, year_text = match.groups()
                try:
                    month = date.strptime(month_name.title(), "%B").month
                except ValueError:
                    return None
                day, year = int(day_text), int(year_text)
            else:
                match = re.fullmatch(
                    r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", text
                )
                if not match:
                    return None
                day_text, month_name, year_text = match.groups()
                try:
                    month = date.strptime(month_name.title(), "%b").month
                except ValueError:
                    return None
                day, year = int(day_text), int(year_text)

    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None
