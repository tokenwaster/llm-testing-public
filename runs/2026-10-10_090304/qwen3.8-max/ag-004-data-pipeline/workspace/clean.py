#!/usr/bin/env python3
"""Clean the messy user-signup export (data.csv) into output.json.

Rules, applied in order:
  1. Drop invalid rows: email without '@', empty email, or empty score.
  2. Normalize emails to lowercase.
  3. Normalize dates: 'YYYY-MM-DD' kept, 'DD/MM/YYYY' converted -> 'YYYY-MM-DD'.
  4. Deduplicate by (normalized) email, keeping the highest score.
  5. Sort ascending by email.
"""

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "data.csv"
DST = HERE / "output.json"

ISO_RE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")
SLASH_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")


def normalize_date(raw):
    """Return 'YYYY-MM-DD' or None if the value can't be understood."""
    if raw is None:
        return None
    value = raw.strip()
    if not value:
        return None

    m = ISO_RE.match(value)
    if m:
        y, mo, d = m.groups()
        return f"{int(y):04d}-{int(mo):02d}-{int(d):02d}"

    m = SLASH_RE.match(value)
    if m:
        d, mo, y = m.groups()  # DD/MM/YYYY
        return f"{int(y):04d}-{int(mo):02d}-{int(d):02d}"

    return None


def parse_score(raw):
    """Return an int score, or None if empty/unparseable."""
    if raw is None:
        return None
    value = raw.strip()
    if not value:
        return None
    try:
        num = float(value)
    except ValueError:
        return None
    if num != int(num):  # non-integral scores aren't expected; keep them anyway
        return int(round(num))
    return int(num)


def main():
    with SRC.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)

    best = {}  # normalized email -> record
    for row in rows:
        email = (row.get("email") or "").strip()
        # Rule 1: drop rows with empty email or email lacking '@'
        if not email or "@" not in email:
            continue

        score = parse_score(row.get("score"))
        # Rule 1: drop rows with an empty score
        if score is None:
            continue

        # Rule 2: lowercase emails
        email = email.lower()

        # Rule 3: normalize the signup date
        signup = normalize_date(row.get("signup"))
        if signup is None:
            continue

        record = {"email": email, "signup": signup, "score": score}

        # Rule 4: dedupe by email, keeping the highest score
        existing = best.get(email)
        if existing is None or record["score"] > existing["score"]:
            best[email] = record

    # Rule 5: sort ascending by email
    result = sorted(best.values(), key=lambda r: r["email"])

    with DST.open("w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
        fh.write("\n")

    print(f"wrote {len(result)} records to {DST.name}")


if __name__ == "__main__":
    main()
