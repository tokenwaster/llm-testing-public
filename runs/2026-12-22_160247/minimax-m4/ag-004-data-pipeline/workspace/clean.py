#!/usr/bin/env python3
"""Clean the messy signup export in data.csv and write output.json."""

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "data.csv"
DST = HERE / "output.json"

ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DMY_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")


def normalize_date(value: str) -> str:
    """Return the date as YYYY-MM-DD (keep ISO as is, convert DD/MM/YYYY)."""
    value = value.strip()
    if ISO_RE.match(value):
        return value
    m = DMY_RE.match(value)
    if m:
        day, month, year = m.groups()
        return f"{year}-{int(month):02d}-{int(day):02d}"
    raise ValueError(f"Unrecognized date format: {value!r}")


def main() -> None:
    with SRC.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)

        # 1. Drop invalid rows.
        rows = []
        for raw in reader:
            email = (raw.get("email") or "").strip()
            score = (raw.get("score") or "").strip()
            signup = (raw.get("signup") or "").strip()

            if not email or "@" not in email:
                continue  # no '@' or empty email
            if not score:
                continue  # empty score

            # 2. Normalize email.
            email = email.lower()
            # 3. Normalize date.
            signup = normalize_date(signup)

            rows.append({"email": email, "signup": signup, "score": int(score)})

    # 4. Deduplicate by email, keeping the highest score.
    best = {}
    for row in rows:
        cur = best.get(row["email"])
        if cur is None or row["score"] > cur["score"]:
            best[row["email"]] = row

    # 5. Sort by email ascending.
    records = [best[email] for email in sorted(best)]

    DST.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(records)} records to {DST}")


if __name__ == "__main__":
    main()
