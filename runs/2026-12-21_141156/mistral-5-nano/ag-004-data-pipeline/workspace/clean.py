import csv
import json
from datetime import datetime


def normalize_date(value):
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    raise ValueError(f"Unsupported signup date: {value!r}")


with open("data.csv", newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))

# 1. Drop invalid rows.
valid_rows = []
for row in rows:
    email = (row["email"] or "").strip()
    score = (row["score"] or "").strip()
    if not email or "@" not in email or not score:
        continue
    valid_rows.append({
        # 2. Normalize emails to lowercase.
        "email": email.lower(),
        # 3. Normalize dates.
        "signup": normalize_date(row["signup"]),
        "score": int(score),
    })

# 4. Deduplicate by email, retaining the row with the highest score.
by_email = {}
for row in valid_rows:
    current = by_email.get(row["email"])
    if current is None or row["score"] > current["score"]:
        by_email[row["email"]] = row

# 5. Sort by email ascending.
result = [by_email[email] for email in sorted(by_email)]

with open("output.json", "w", encoding="utf-8") as destination:
    json.dump(result, destination, indent=2)
    destination.write("\n")
