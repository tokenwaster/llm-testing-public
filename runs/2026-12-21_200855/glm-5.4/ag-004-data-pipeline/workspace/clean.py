import csv
import json

rows = []
with open("data.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

# 1. Drop invalid rows: no '@' in email, empty email, or empty score
valid = []
for row in rows:
    email = (row.get("email") or "").strip()
    score = (row.get("score") or "").strip()
    if not email or "@" not in email or not score:
        continue
    valid.append({"email": email, "signup": row["signup"].strip(), "score": int(score)})

# 2. Normalize emails to lowercase
for r in valid:
    r["email"] = r["email"].lower()

# 3. Normalize dates: keep YYYY-MM-DD, convert DD/MM/YYYY
for r in valid:
    s = r["signup"]
    if "/" in s:
        dd, mm, yyyy = s.split("/")
        r["signup"] = f"{yyyy}-{int(mm):02d}-{int(dd):02d}"

# 4. Deduplicate by email, keeping highest score
best = {}
for r in valid:
    if r["email"] not in best or r["score"] > best[r["email"]]["score"]:
        best[r["email"]] = r

# 5. Sort by email ascending
result = sorted(best.values(), key=lambda r: r["email"])
result = [{"email": r["email"], "signup": r["signup"], "score": r["score"]} for r in result]

with open("output.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
