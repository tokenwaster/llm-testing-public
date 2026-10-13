#!/usr/bin/env python3
"""
normalize_date module

Provides the `normalize_date` function that accepts a string representing a date in one of four
formats and returns it in ISO 8601 format (YYYY-MM-DD) if valid, otherwise None.
"""

import re
from datetime import date


# Mapping from month name / abbreviation to numeric value
_MONTH_MAP = {
    "january": 1,
    "jan": 1,
    "february": 2,
    "feb": 2,
    "march": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "june": 6,
    "jun": 6,
    "july": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sep": 9,
    "october": 10,
    "oct": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dec": 12,
}


def _parse_iso(match: re.Match) -> str | None:
    """Parse ISO format YYYY-MM-DD."""
    year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
    return _validate_and_format(year, month, day)


def _parse_slash(match: re.Match) -> str | None:
    """Parse DD/MM/YYYY with slashes."""
    day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
    return _validate_and_format(year, month, day)


def _parse_full_name(match: re.Match) -> str | None:
    """Parse 'Month D, YYYY' with full month name."""
    month_str, day, year = match.group(1), int(match.group(2)), int(match.group(3))
    month = _MONTH_MAP.get(month_str.lower())
    if month is None:
        return None
    return _validate_and_format(year, month, day)


def _parse_abbrev(match: re.Match) -> str | None:
    """Parse 'D Mon YYYY' with 3-letter month abbreviation."""
    day, month_str, year = int(match.group(1)), match.group(2), int(match.group(3))
    month = _MONTH_MAP.get(month_str.lower())
    if month is None:
        return None
    return _validate_and_format(year, month, day)


def _validate_and_format(year: int, month: int, day: int) -> str | None:
    """Validate date components and format as ISO string."""
    try:
        d = date(year, month, day)
    except ValueError:
        return None
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


# Compile regex patterns with re.IGNORECASE where appropriate
_PATTERNS = [
    (re.compile(r"^\s*(\d{4})-(\d{2})-(\d{2})\s*$"), _parse_iso),
    (re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$"), _parse_slash),
    (
        re.compile(
            r"^\s*([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})\s*$",
            re.IGNORECASE,
        ),
        _parse_full_name,
    ),
    (
        re.compile(r"^\s*(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})\s*$", re.IGNORECASE),
        _parse_abbrev,
    ),
]


def normalize_date(text: str) -> str | None:
    """
    Convert a date string in one of four supported formats to ISO YYYY-MM-DD.

    Parameters
    ----------
    text : str
        Input date string.

    Returns
    -------
    str | None
        ISO formatted date if valid, otherwise None.
    """
    for pattern, handler in _PATTERNS:
        match = pattern.match(text)
        if match:
            return handler(match)
    return None


# For quick manual testing (this block is ignored when imported as a module)
if __name__ == "__main__":
    test_cases = [
        "2024-03-05",
        " 5/3/2024 ",
        "March 5, 2024",
        "5 Mar 2024",
        "31/02/2024",
        "2024-13-01",
        "Feb 29, 2019",  # invalid
    ]
    for tc in test_cases:
        print(f"{tc!r} -> {normalize_date(tc)!r}")
