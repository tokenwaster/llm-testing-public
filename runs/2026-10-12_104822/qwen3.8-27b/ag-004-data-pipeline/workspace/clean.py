import csv
import json
import re

def normalize_date(value):
    value = value.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return value
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
        d, m, y = value.split("/")
        return f"{y}-{m}-{d}"
    raise ValueError(f"Unrecognized date format: {value!r}")

rows = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for raw in reader:
        email = (raw.get("email") or "").strip()
        signup = (raw.get("signup") or "").strip()
        score = (raw.get("score") or "").strip()

        # 1. Drop invalid rows
        if not email or "@" not in email or not score:
            continue

        # 2. Normalize email
        email = email.lower()

        # 3. Normalize date
        signup = normalize_date(signup)
        score = int(score)

        # 4. Deduplicate by email: keep highest score (scores unique per email)
        existing = next((r for r in rows if r["email"] == email), None)
        if existing is None or score > existing["score"]:
            if existing is not None:
                rows[rows.index(existing)] = {"email": email, "signup": signup, "score": score}
            else:
                rows.append({"email": email, "signup": signup, "score": score})

# 5. Sort by email ascending
rows.sort(key=lambda r: r["email"])

with open("output.json", "w") as f:
    json.dump(rows, f, indent=2)

print(json.dumps(rows, indent=2))
