import csv
import json
from datetime import datetime

INPUT = "data.csv"
OUTPUT = "output.json"

records = {}

with open(INPUT, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get("email") or "").strip()
        signup = (row.get("signup") or "").strip()
        score_raw = (row.get("score") or "").strip()

        # Rule 1: drop invalid rows
        if "@" not in email or email == "" or score_raw == "":
            continue

        # Rule 2: normalize emails to lowercase
        email = email.lower()

        # Rule 3: normalize dates
        try:
            dt = datetime.strptime(signup, "%Y-%m-%d")
        except ValueError:
            dt = datetime.strptime(signup, "%d/%m/%Y")
        signup_norm = dt.strftime("%Y-%m-%d")

        score = int(score_raw)

        # Rule 4: deduplicate by email, keep highest score
        if email not in records or score > records[email]["score"]:
            records[email] = {"email": email, "signup": signup_norm, "score": score}

# Rule 5: sort by email ascending
result = [records[e] for e in sorted(records.keys())]

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
