import datetime

def normalize_date(text: str) -> str | None:
    text = text.strip()

    # Format 1: ISO "YYYY-MM-DD"
    try:
        dt = datetime.datetime.strptime(text, "%Y-%m-%d")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass

    # Format 2: day/month/year with slashes ("05/03/2024" or "5/3/2024")
    try:
        dt = datetime.datetime.strptime(text, "%d/%m/%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass

    # Format 3: full month name, day, comma, year ("March 5, 2024")
    try:
        dt = datetime.datetime.strptime(text, "%B %d, %Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass

    # Format 4: abbreviated month, day, year ("5 Mar 2024")
    try:
        dt = datetime.datetime.strptime(text, "%d %b %Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass

    return None
