import csv
import json

input_path = "data.csv"
output_path = "output.json"

records = {}  # email -> {email, signup, score}

with open(input_path, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email_raw = (row.get("email") or "").strip()
        signup_raw = (row.get("signup") or "").strip()
        score_raw = (row.get("score") or "").strip()

        # 1. Drop invalid rows
        if not email_raw or "@" not in email_raw or not score_raw:
            continue

        # 2. Normalize emails
        email = email_raw.lower()

        # parse score as int
        try:
            score = int(score_raw)
        except ValueError:
            continue  # treat non-integer score as invalid? skip

        # 3. Normalize dates
        signup = signup_raw
        if "/" in signup_raw:
            # DD/MM/YYYY -> YYYY-MM-DD
            parts = signup_raw.split("/")
            if len(parts) == 3:
                dd, mm, yyyy = parts
                signup = f"{yyyy.zfill(4)}-{mm.zfill(2)}-{dd.zfill(2)}"
        # else assume YYYY-MM-DD keep as is

        # 4. Deduplicate by email: keep highest score
        if email not in records or score > records[email]["score"]:
            records[email] = {"email": email, "signup": signup, "score": score}

# 5. Sort by email ascending
sorted_records = sorted(records.values(), key=lambda r: r["email"])

with open(output_path, "w", encoding="utf-8") as out:
    json.dump(sorted_records, out, indent=2)

print(f"Wrote {len(sorted_records)} records to {output_path}")
print(json.dumps(sorted_records, indent=2))
