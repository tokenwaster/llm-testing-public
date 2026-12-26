import csv
import json
import re
from datetime import datetime

SRC = "data.csv"
DST = "output.json"

ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DMY = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")

records = []

with open(SRC, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email_raw = row["email"]
        signup_raw = row["signup"]
        score_raw = row["score"]

        # Rule 1: drop invalid rows
        if email_raw is None or email_raw == "":
            continue
        if "@" not in email_raw:
            continue
        if score_raw is None or score_raw.strip() == "":
            continue

        # Rule 2: normalize email to lowercase
        email = email_raw.lower()

        # Rule 3: normalize dates -> YYYY-MM-DD
        signup = signup_raw.strip()
        if ISO.match(signup):
            date_out = signup
        else:
            m = DMY.match(signup)
            if m:
                d, mo, y = m.group(1), m.group(2), m.group(3)
                date_out = f"{y}-{mo}-{d}"
                # sanity check it's a real date
                datetime.strptime(date_out, "%Y-%m-%d")
            else:
                continue  # unrecognized format: cannot normalize

        score = int(score_raw.strip())
        records.append({"email": email, "signup": date_out, "score": score})

# Rule 4: deduplicate by email, keep highest score
best = {}
for rec in records:
    cur = best.get(rec["email"])
    if cur is None or rec["score"] > cur["score"]:
        best[rec["email"]] = rec

deduped = list(best.values())

# Rule 5: sort by email ascending
deduped.sort(key=lambda r: r["email"])

with open(DST, "w", encoding="utf-8") as f:
    json.dump(deduped, f, indent=2)
    f.write("\n")

print(json.dumps(deduped, indent=2))
