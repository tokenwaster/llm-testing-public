import csv
import json
import re
from datetime import datetime

rows = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row.get("email", "").strip()
        signup = row.get("signup", "").strip()
        score_str = row.get("score", "").strip()

        # 1. Drop invalid rows
        if not email or "@" not in email:
            continue
        if not signup or not score_str:
            continue

        # 2. Normalize email to lowercase
        email = email.lower()

        # 3. Normalize dates
        # Try DD/MM/YYYY first
        if re.match(r"^\d{2}/\d{2}/\d{4}$", signup):
            try:
                signup = datetime.strptime(signup, "%d/%m/%Y").strftime("%Y-%m-%d")
            except ValueError:
                continue
        # Try YYYY-MM-DD
        elif re.match(r"^\d{4}-\d{2}-\d{2}$", signup):
            try:
                datetime.strptime(signup, "%Y-%m-%d")
            except ValueError:
                continue
        else:
            continue

        score = int(score_str)
        rows.append({"email": email, "signup": signup, "score": score})

# 4. Deduplicate by email, keep highest score
best = {}
for r in rows:
    if r["email"] not in best or r["score"] > best[r["email"]]["score"]:
        best[r["email"]] = r

# 5. Sort by email ascending
result = sorted(best.values(), key=lambda x: x["email"])

with open("output.json", "w") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
