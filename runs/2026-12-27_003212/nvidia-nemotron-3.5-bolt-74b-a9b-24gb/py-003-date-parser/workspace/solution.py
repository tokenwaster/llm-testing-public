import calendar
import re
from datetime import date

_MONTH_NAME_TO_NUM = {
    calendar.month_name[i].lower(): i for i in range(1, 13)
}
_MONTH_ABBR_TO_NUM = {
    calendar.month_abbr[i].lower(): i for i in range(1, 13)
}

_ISO_RE = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})$")
_SLASH_RE = re.compile(r"^([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})$")
_FULL_MONTH_RE = re.compile(r"^([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})$")
_ABBR_MONTH_RE = re.compile(r"^([0-9]{1,2}) ([A-Za-z]{3}) ([0-9]{4})$")


def _to_iso(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()
    if not s:
        return None

    m = _ISO_RE.match(s)
    if m:
        return _to_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = _SLASH_RE.match(s)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return _to_iso(year, month, day)

    m = _FULL_MONTH_RE.match(s)
    if m:
        month = _MONTH_NAME_TO_NUM.get(m.group(1).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(2)))

    m = _ABBR_MONTH_RE.match(s)
    if m:
        month = _MONTH_ABBR_TO_NUM.get(m.group(2).lower())
        if month is None:
            return None
        return _to_iso(int(m.group(3)), month, int(m.group(1)))

    return None
