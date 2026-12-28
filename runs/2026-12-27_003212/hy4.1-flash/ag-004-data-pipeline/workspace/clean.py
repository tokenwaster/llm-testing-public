import csv
import json
from datetime import datetime


def normalize_date(value):
    value = value.strip()
    if "-" in value:
        # YYYY-MM-DD
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")
    # DD/MM/YYYY
    return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")


def main():
    with open("data.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # 1. Drop invalid rows
    valid = [
        r for r in rows
        if r["email"].strip() and "@" in r["email"] and r["score"].strip() != ""
    ]

    # 2. Normalize emails; 3. Normalize dates
    records = []
    for r in valid:
        records.append({
            "email": r["email"].strip().lower(),
            "signup": normalize_date(r["signup"]),
            "score": int(r["score"].strip()),
        })

    # 4. Deduplicate by email, keeping highest score
    best = {}
    for rec in records:
        email = rec["email"]
        if email not in best or rec["score"] > best[email]["score"]:
            best[email] = rec

    # 5. Sort by email ascending
    result = [best[e] for e in sorted(best)]

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
