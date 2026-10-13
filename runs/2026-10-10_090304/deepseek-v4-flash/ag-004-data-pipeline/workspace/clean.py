import csv
import json
import re

def normalize_date(value):
    value = value.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return value
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", value)
    if m:
        day, month, year = m.groups()
        return f"{year}-{month}-{day}"
    raise ValueError(f"Unrecognized date format: {value!r}")

records = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row["email"] or "").strip()
        score = (row["score"] or "").strip()
        # Rule 1: drop invalid rows
        if "@" not in email or email == "" or score == "":
            continue
        # Rule 2: normalize email
        email = email.lower()
        # Rule 3: normalize date
        signup = normalize_date(row["signup"])
        records.append({"email": email, "signup": signup, "score": int(score)})

# Rule 4: deduplicate by email, keep highest score (scores unique per email)
best = {}
for rec in records:
    cur = best.get(rec["email"])
    if cur is None or rec["score"] > cur["score"]:
        best[rec["email"]] = rec

# Rule 5: sort by email ascending
result = [best[k] for k in sorted(best)]

with open("output.json", "w") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))