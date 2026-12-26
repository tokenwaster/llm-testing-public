import csv
import json
from datetime import datetime


def normalize_date(value):
    value = value.strip()
    if "/" in value:
        return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")
    # Validate ISO dates while preserving the required YYYY-MM-DD representation.
    return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")


# Drop invalid rows first.
valid_rows = []
with open("data.csv", newline="", encoding="utf-8") as source:
    for row in csv.DictReader(source):
        email = (row.get("email") or "").strip()
        score = (row.get("score") or "").strip()
        if not email or "@" not in email or not score:
            continue
        valid_rows.append({
            "email": email.lower(),
            "signup": normalize_date(row.get("signup") or ""),
            "score": int(score),
        })

# Deduplicate by normalized email, retaining the highest-scoring row.
best_by_email = {}
for row in valid_rows:
    current = best_by_email.get(row["email"])
    if current is None or row["score"] > current["score"]:
        best_by_email[row["email"]] = row

result = [best_by_email[email] for email in sorted(best_by_email)]
with open("output.json", "w", encoding="utf-8") as destination:
    json.dump(result, destination, indent=2)
    destination.write("\n")
