import csv
import json
import re
from datetime import datetime


def normalize_date(value: str) -> str:
    # YYYY-MM-DD (already ISO): keep as is
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return value
    # DD/MM/YYYY -> YYYY-MM-DD
    day, month, year = map(int, value.split("/"))
    return datetime(year, month, day).strftime("%Y-%m-%d")


def main():
    records = []
    with open("data.csv", "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = row["email"].strip()
            signup = row["signup"].strip()
            score_raw = row["score"].strip()

            # Rule 1: drop invalid rows
            if not email or "@" not in email or score_raw == "":
                continue

            email_norm = email.lower()
            signup_norm = normalize_date(signup)
            score = int(score_raw)

            records.append({
                "email": email_norm,
                "signup": signup_norm,
                "score": score,
            })

    # Rule 4: deduplicate by email, keep highest score
    best = {}
    for rec in records:
        e = rec["email"]
        if e not in best or rec["score"] > best[e]["score"]:
            best[e] = rec

    final = sorted(best.values(), key=lambda r: r["email"])

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(final, f, indent=2)

    print("output.json:")
    print(json.dumps(final, indent=2))


if __name__ == "__main__":
    main()
