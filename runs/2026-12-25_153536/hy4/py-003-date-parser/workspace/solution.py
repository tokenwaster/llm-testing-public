import re
import sys
from datetime import date
from typing import Optional

_MONTH_NAMES = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

_MONTH_ABBR = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}

_ISO_RE = re.compile(
    r"(?P<year>[0-9]{4})-(?P<month>[0-9]{2})-(?P<day>[0-9]{2})",
    re.ASCII,
)
_DMY_RE = re.compile(
    r"(?P<day>[0-9]{1,2})/(?P<month>[0-9]{1,2})/(?P<year>[0-9]{4})",
    re.ASCII,
)
_TEXT_FLAGS = re.IGNORECASE | re.ASCII
_FULL_RE = re.compile(
    r"(?P<month>[A-Za-z]+) (?P<day>[0-9]{1,2}), (?P<year>[0-9]{4})",
    _TEXT_FLAGS,
)
_ABBR_RE = re.compile(
    r"(?P<day>[0-9]{1,2}) (?P<month>[A-Za-z]{3}) (?P<year>[0-9]{4})",
    _TEXT_FLAGS,
)


def _as_iso(year, month, day):
    try:
        y = int(year)
        m = int(month)
        d = int(day)
        date(y, m, d)
    except (TypeError, ValueError, OverflowError):
        return None
    return "{y:04d}-{m:02d}-{d:02d}".format(y=y, m=m, d=d)


def _normalize_date(text):
    if not isinstance(text, str):
        return None

    text = text.strip()

    match = _ISO_RE.fullmatch(text)
    if match:
        return _as_iso(
            match.group("year"),
            match.group("month"),
            match.group("day"),
        )

    match = _DMY_RE.fullmatch(text)
    if match:
        return _as_iso(
            match.group("year"),
            match.group("month"),
            match.group("day"),
        )

    match = _FULL_RE.fullmatch(text)
    if match:
        month = _MONTH_NAMES.get(match.group("month").lower())
        if month is None:
            return None
        return _as_iso(match.group("year"), month, match.group("day"))

    match = _ABBR_RE.fullmatch(text)
    if match:
        month = _MONTH_ABBR.get(match.group("month").lower())
        if month is None:
            return None
        return _as_iso(match.group("year"), month, match.group("day"))

    return None


if sys.version_info >= (3, 10):
    def normalize_date(text: str) -> str | None:
        return _normalize_date(text)
else:
    def normalize_date(text: str) -> Optional[str]:
        return _normalize_date(text)
