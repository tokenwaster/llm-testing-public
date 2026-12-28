import csv
import json
from datetime import datetime

records = []
with open("data.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get("email") or "").strip()
        score_str = (row.get("score") or "").strip()
        signup = (row.get("signup") or "").strip()

        # 1. Drop invalid rows
        if "@" not in email or not email or not score_str:
            continue

        # 2. Normalize emails
        email = email.lower()

        # 3. Normalize dates
        if "/" in signup:
            signup = datetime.strptime(signup, "%d/%m/%Y").strftime("%Y-%m-%d")

        score = int(score_str)

        # 4. Deduplicate by email keeping highest score
        existing = next((r for r in records if r["email"] == email), None)
        if existing is None:
            records.append({"email": email, "signup": signup, "score": score})
        elif score > existing["score"]:
            existing.update({"signup": signup, "score": score})

# 5. Sort by email ascending
records.sort(key=lambda r: r["email"])

with open("output.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)

print(json.dumps(records, indent=2))
