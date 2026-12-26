"""Convert date strings written in four common formats into ISO ``YYYY-MM-DD``.

Supported input formats
-----------------------
1. ``2024-03-05``     ISO 8601 (validated, returned unchanged in ISO form)
2. ``05/03/2024``     day / month / year separated by slashes (padding optional)
3. ``March 5, 2024``  full English month name, day, comma, 4-digit year
4. ``5 Mar 2024``     day, 3-letter English month abbreviation, 4-digit year

Anything that does not match one of those shapes -- including impossible
calendar dates such as ``31/02/2024`` -- normalizes to ``None``.

Only the Python standard library is used (``re`` and ``datetime``).
"""

from __future__ import annotations

import re
from datetime import date

__all__ = ["normalize_date"]


# --------------------------------------------------------------------------
# Month lookups (case-insensitive)
# --------------------------------------------------------------------------

_MONTHS: tuple[str, ...] = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)

#: full English month name -> month number (1-12)
_MONTH_NUMBERS: dict[str, int] = {
    name: number for number, name in enumerate(_MONTHS, start=1)
}

#: 3-letter English month abbreviation -> month number (1-12)
_MONTH_ABBREVS: dict[str, int] = {
    name[:3]: number for number, name in enumerate(_MONTHS, start=1)
}


# --------------------------------------------------------------------------
# Accepted textual shapes (matched with re.fullmatch on the stripped string)
# --------------------------------------------------------------------------

# 1. ISO: 2024-03-05
_ISO_RE = re.compile(r"(?P<year>[0-9]{4})-(?P<month>[0-9]{1,2})-(?P<day>[0-9]{1,2})")

# 2. Slashed day/month/year: 05/03/2024 or 5/3/2024
_SLASHED_RE = re.compile(
    r"(?P<day>[0-9]{1,2})/(?P<month>[0-9]{1,2})/(?P<year>[0-9]{4})"
)

# 3. "March 5, 2024"
_LONG_MONTH_RE = re.compile(
    r"(?P<month>[A-Za-z]+)\s+(?P<day>[0-9]{1,2})\s*,\s*(?P<year>[0-9]{4})"
)

# 4. "5 Mar 2024"
_SHORT_MONTH_RE = re.compile(
    r"(?P<day>[0-9]{1,2})\s+(?P<month>[A-Za-z]{3})\s+(?P<year>[0-9]{4})"
)


def _to_iso(year: int, month: int, day: int) -> str | None:
    """Return ``YYYY-MM-DD`` for a real calendar date, else ``None``."""
    try:
        value = date(year, month, day)
    except ValueError:  # e.g. Feb 30, month 0, year 0, day > days in month
        return None
    return "{:04d}-{:02d}-{:02d}".format(value.year, value.month, value.day)


def normalize_date(text: str) -> str | None:
    """Normalize *text* to ISO ``YYYY-MM-DD``.

    Parameters
    ----------
    text:
        A date string in one of the four supported formats (surrounding
        whitespace is ignored, month names/abbreviations are
        case-insensitive).

    Returns
    -------
    str or None
        The date in ``YYYY-MM-DD`` form, or ``None`` if *text* does not match
        one of the supported formats or is not a real calendar date.

    Examples
    --------
    >>> normalize_date("  2024-03-05 ")
    '2024-03-05'
    >>> normalize_date("5/3/2024")
    '2024-03-05'
    >>> normalize_date("March 5, 2024")
    '2024-03-05'
    >>> normalize_date("5 MAR 2024")
    '2024-03-05'
    >>> normalize_date("31/02/2024") is None
    True
    """
    if not isinstance(text, str):
        return None

    candidate = text.strip()
    if not candidate:
        return None

    # Format 1: already ISO ------------------------------------------------
    match = _ISO_RE.fullmatch(candidate)
    if match:
        return _to_iso(
            int(match.group("year")),
            int(match.group("month")),
            int(match.group("day")),
        )

    # Format 2: day/month/year with slashes -------------------------------
    match = _SLASHED_RE.fullmatch(candidate)
    if match:
        return _to_iso(
            int(match.group("year")),
            int(match.group("month")),
            int(match.group("day")),
        )

    # Format 3: "March 5, 2024" -------------------------------------------
    match = _LONG_MONTH_RE.fullmatch(candidate)
    if match:
        month_number = _MONTH_NUMBERS.get(match.group("month").lower())
        if month_number is None:
            return None
        return _to_iso(
            int(match.group("year")),
            month_number,
            int(match.group("day")),
        )

    # Format 4: "5 Mar 2024" ----------------------------------------------
    match = _SHORT_MONTH_RE.fullmatch(candidate)
    if match:
        month_number = _MONTH_ABBREVS.get(match.group("month").lower())
        if month_number is None:
            return None
        return _to_iso(
            int(match.group("year")),
            month_number,
            int(match.group("day")),
        )

    # No supported format matched.
    return None
