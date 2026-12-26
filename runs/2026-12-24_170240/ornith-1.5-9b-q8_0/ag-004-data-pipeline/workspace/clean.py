import csv
import json
import re
from datetime import datetime

INPUT = "data.csv"
OUTPUT = "output.json"


def has_at(email):
    return "@" in email


def normalize_date(value):
    """Return YYYY-MM-DD for both YYYY-MM-DD and DD/MM/YYYY formats."""
    value = value.strip()
    # YYYY-MM-DD -> keep as is
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return value
    # DD/MM/YYYY -> convert
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
        d = datetime.strptime(value, "%d/%m/%Y")
        return d.strftime("%Y-%m-%d")
    return None


records = []
with open(INPUT, newline="") as f:
    reader = csv.DictReader(f)
    for raw in reader:
        email = (raw.get("email") or "").strip()
        signup = (raw.get("signup") or "").strip()
        score_raw = (raw.get("score") or "").strip()

        # Rule 1: drop invalid rows
        if email == "":
            continue
        if not has_at(email):
            continue
        if score_raw == "":
            continue

        # Parse score
        try:
            score = int(score_raw)
        except ValueError:
            continue

        # Rule 2: normalize email to lowercase
        email = email.lower()

        # Rule 3: normalize date
        signup = normalize_date(signup)
        if signup is None:
            continue

        records.append({"email": email, "signup": signup, "score": score})

# Rule 4: deduplicate by email, keep highest score
by_email = {}
for r in records:
    if r["email"] in by_email:
        if r["score"] > by_email[r["email"]]["score"]:
            by_email[r["email"]] = r
    else:
        by_email[r["email"]] = r
records = list(by_email.values())

# Rule 5: sort by email ascending
records.sort(key=lambda r: r["email"])

with open(OUTPUT, "w") as f:
    json.dump(records, f, indent=2)

print(json.dumps(records, indent=2))
