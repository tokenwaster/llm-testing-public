import csv
import json
from datetime import datetime

records_by_email = {}

with open("data.csv", mode="r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get("email") or "").strip()
        signup = (row.get("signup") or "").strip()
        score_str = (row.get("score") or "").strip()

        # 1. Drop invalid rows: email contains no '@', email is empty, or score is empty
        if not email or "@" not in email or not score_str:
            continue

        # 2. Normalize emails to lowercase
        email = email.lower()

        # 3. Normalize dates: YYYY-MM-DD or DD/MM/YYYY -> YYYY-MM-DD
        if "/" in signup:
            dt = datetime.strptime(signup, "%d/%m/%Y")
            signup_norm = dt.strftime("%Y-%m-%d")
        else:
            dt = datetime.strptime(signup, "%Y-%m-%d")
            signup_norm = dt.strftime("%Y-%m-%d")

        score = int(score_str)

        # 4. Deduplicate by email: keep row with highest score
        if email not in records_by_email or score > records_by_email[email]["score"]:
            records_by_email[email] = {
                "email": email,
                "signup": signup_norm,
                "score": score,
            }

# 5. Sort remaining records by email, ascending
result = sorted(records_by_email.values(), key=lambda r: r["email"])

with open("output.json", mode="w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
    f.write("\n")

print("Wrote", len(result), "records to output.json")
