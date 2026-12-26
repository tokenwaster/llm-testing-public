#!/usr/bin/env python3
"""Clean data.csv and write output.json per the specified rules."""
import csv
import json
import re
from datetime import datetime

INPUT = "data.csv"
OUTPUT = "output.json"

DATE_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_SLASH = re.compile(r"^\d{2}/\d{2}/\d{4}$")


def normalize_date(raw):
    """Return YYYY-MM-DD, accepting YYYY-MM-DD or DD/MM/YYYY input."""
    s = raw.strip()
    if DATE_ISO.match(s):
        d = datetime.strptime(s, "%Y-%m-%d")
        return d.strftime("%Y-%m-%d")
    if DATE_SLASH.match(s):
        d = datetime.strptime(s, "%d/%m/%Y")
        return d.strftime("%Y-%m-%d")
    raise ValueError(f"Unrecognized date format: {raw!r}")


def normalize_score(raw):
    """Return an int; raise if empty or non-numeric."""
    s = raw.strip()
    if s == "":
        raise ValueError("empty score")
    f = float(s)
    if not f.is_integer():
        raise ValueError(f"non-integer score: {raw!r}")
    return int(f)


def main():
    with open(INPUT, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = []
        for raw in reader:
            email = (raw.get("email") or "").strip()
            signup_raw = (raw.get("signup") or "").strip()
            score_raw = raw.get("score") or ""

            # Rule 1: drop invalid rows
            if email == "" or "@" not in email or score_raw.strip() == "":
                continue

            # Rule 2: normalize emails to lowercase
            email = email.lower()

            # Rule 3: normalize dates
            signup = normalize_date(signup_raw)
            score = normalize_score(score_raw)

            rows.append({"email": email, "signup": signup, "score": score})

    # Rule 4: dedupe by email, keeping highest score (no ties per spec)
    best = {}
    for row in rows:
        prev = best.get(row["email"])
        if prev is None or row["score"] > prev["score"]:
            best[row["email"]] = row

    # Rule 5: sort by email ascending
    out = [best[e] for e in sorted(best)]

    with open(OUTPUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")

    print(f"read rows (after validation): {len(rows)}")
    print(f"unique emails: {len(out)}")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
