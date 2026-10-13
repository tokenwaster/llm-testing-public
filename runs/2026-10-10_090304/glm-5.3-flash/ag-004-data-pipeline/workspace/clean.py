import csv
import json
from datetime import datetime

INPUT = "data.csv"
OUTPUT = "output.json"

records = {}  # normalized email -> {"email", "signup", "score"}

with open(INPUT, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get("email") or "").strip()
        signup = (row.get("signup") or "").strip()
        score_raw = (row.get("score") or "").strip()

        # 1. Drop invalid rows: no '@', empty email, or empty score.
        if "@" not in email or not email or not score_raw:
            continue

        # 2. Normalize email to lowercase.
        email = email.lower()

        # 3. Normalize date to YYYY-MM-DD.
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                signup = datetime.strptime(signup, fmt).strftime("%Y-%m-%d")
                break
            except ValueError:
                continue

        score = int(score_raw)

        # 4. Deduplicate by email, keeping the highest score.
        if email not in records or score > records[email]["score"]:
            records[email] = {"email": email, "signup": signup, "score": score}

# 5. Sort by email ascending and write JSON array.
cleaned = sorted(records.values(), key=lambda r: r["email"])

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(cleaned, f, indent=2)
    f.write("\n")

print(f"Wrote {len(cleaned)} records to {OUTPUT}")
for r in cleaned:
    print(r)