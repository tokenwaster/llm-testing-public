import csv
import json
from datetime import datetime

SRC = "data.csv"
DST = "output.json"


def normalize_date(raw):
    raw = raw.strip()
    if not raw:
        return None
    # Already ISO
    if len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
        datetime.strptime(raw, "%Y-%m-%d")  # validate
        return raw
    # DD/MM/YYYY
    if len(raw) == 10 and raw[2] == "/" and raw[5] == "/":
        return datetime.strptime(raw, "%d/%m/%Y").strftime("%Y-%m-%d")
    raise ValueError(f"Unrecognized date format: {raw!r}")


rows = []
with open(SRC, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for rec in reader:
        email = (rec.get("email") or "").strip()
        signup = (rec.get("signup") or "").strip()
        score_raw = (rec.get("score") or "").strip()

        # Rule 1: drop invalid rows
        if not email or "@" not in email or not score_raw:
            continue

        # Rule 2: normalize email
        email = email.lower()

        # Rule 3: normalize date
        signup = normalize_date(signup)

        # score as integer
        score = int(score_raw)

        rows.append({"email": email, "signup": signup, "score": score})

# Rule 4: dedupe by email, keep highest score
best = {}
for r in rows:
    cur = best.get(r["email"])
    if cur is None or r["score"] > cur["score"]:
        best[r["email"]] = r

# Rule 5: sort by email ascending
result = sorted(best.values(), key=lambda r: r["email"])

with open(DST, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
    f.write("\n")

print(f"Wrote {len(result)} records to {DST}")
for r in result:
    print(r)
