import re
from datetime import date

_MONTHS_FULL = ["january", "february", "march", "april", "may", "june",
                "july", "august", "september", "october", "november", "december"]
_MONTHS_ABBR = ["jan", "feb", "mar", "apr", "may", "jun",
                "jul", "aug", "sep", "oct", "nov", "dec"]


def normalize_date(text: str) -> str | None:
    if not isinstance(text, str):
        return None
    s = text.strip()

    def _build(y, m, d):
        try:
            return date(y, m, d).isoformat()
        except ValueError:
            return None

    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return _build(int(m[1]), int(m[2]), int(m[3]))

    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return _build(int(m[3]), int(m[2]), int(m[1]))

    m = re.fullmatch(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", s)
    if m:
        name = m[1].lower()
        if name in _MONTHS_FULL:
            return _build(int(m[3]), _MONTHS_FULL.index(name) + 1, int(m[2]))
        return None

    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})", s)
    if m:
        name = m[2].lower()
        if name in _MONTHS_ABBR:
            return _build(int(m[3]), _MONTHS_ABBR.index(name) + 1, int(m[1]))
        return None

    return None
