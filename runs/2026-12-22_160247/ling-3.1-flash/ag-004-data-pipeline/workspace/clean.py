#!/usr/bin/env python3
"""Clean messy user signup export (data.csv) -> output.json.

Rules (applied in order):
1. Drop invalid rows: email has no '@', email empty, or score empty.
2. Normalize emails to lowercase.
3. Normalize dates: YYYY-MM-DD kept, DD/MM/YYYY converted -> YYYY-MM-DD.
4. Deduplicate by email, keeping the row with the highest score.
5. Sort by email ascending.
"""

import csv
import json
import re
from datetime import datetime

INPUT = "data.csv"
OUTPUT = "output.json"

DATE_SLASH_RE = re.compile(r"^\d{2}/\d{2}/\d{4}$")  # DD/MM/YYYY
DATE_DASH_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")   # YYYY-MM-DD


def normalize_date(raw: str) -> str:
    """Return date as YYYY-MM-DD, accepting YYYY-MM-DD or DD/MM/YYYY."""
    value = raw.strip()
    if DATE_DASH_RE.match(value):
        # Already ISO; validate it is a real date.
        datetime.strptime(value, "%Y-%m-%d")
        return value
    if DATE_SLASH_RE.match(value):
        return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")
    raise ValueError(f"Unrecognized date format: {raw!r}")


def clean(rows):
    # Rule 1: drop invalid rows (email empty / no '@', or score empty).
    valid = []
    for row in rows:
        email = (row.get("email") or "").strip()
        score_raw = (row.get("score") or "").strip()
        if not email or "@" not in email or not score_raw:
            continue
        valid.append((email, row.get("signup") or "", score_raw))

    # Rule 2: lowercase emails. Rule 3: normalize dates. Rule 4: dedupe by
    # email keeping highest score (scores unique per email, so no tie-break).
    best = {}
    for email, signup_raw, score_raw in valid:
        email = email.lower()
        signup = normalize_date(signup_raw)
        score = int(score_raw)
        if email not in best or score > best[email]["score"]:
            best[email] = {"email": email, "signup": signup, "score": score}

    # Rule 5: sort by email ascending.
    return [best[k] for k in sorted(best)]


def main():
    with open(INPUT, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    records = clean(rows)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
        f.write("\n")
    print(f"Wrote {len(records)} records to {OUTPUT}")


if __name__ == "__main__":
    main()
