#!/usr/bin/env python3
"""Clean messy user signups (data.csv) -> output.json."""

import csv
import json
import os
import re
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data.csv")
DST = os.path.join(HERE, "output.json")


def normalize_date(value: str) -> str:
    value = value.strip()
    # Already ISO: YYYY-MM-DD
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        datetime.strptime(value, "%Y-%m-%d")  # validate
        return value
    # European: DD/MM/YYYY
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
        return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")
    raise ValueError(f"unrecognized date format: {value!r}")


def main() -> None:
    with open(SRC, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)

    # 1. Drop invalid rows: no '@' in email, empty email, or empty score.
    valid = []
    for row in rows:
        email = (row.get("email") or "").strip()
        score = (row.get("score") or "").strip()
        if not email or "@" not in email:
            continue
        if not score:
            continue
        valid.append(
            {
                # 2. Normalize emails to lowercase.
                "email": email.lower(),
                # 3. Normalize dates to YYYY-MM-DD.
                "signup": normalize_date(row.get("signup") or ""),
                # score as integer
                "score": int(score),
            }
        )

    # 4. Deduplicate by normalized email, keeping the highest score.
    best = {}
    for rec in valid:
        cur = best.get(rec["email"])
        if cur is None or rec["score"] > cur["score"]:
            best[rec["email"]] = rec

    # 5. Sort by email ascending.
    out = [best[k] for k in sorted(best)]

    with open(DST, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")

    print(f"rows in: {len(rows)}  valid: {len(valid)}  out: {len(out)}")
    for rec in out:
        print(rec)


if __name__ == "__main__":
    main()
