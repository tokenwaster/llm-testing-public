import csv
import json
from datetime import datetime

rows = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

# Step 1: Drop invalid rows
valid = []
for row in rows:
    email = row["email"].strip()
    signup = row["signup"].strip()
    score = row["score"].strip()
    if "@" not in email or email == "" or score == "":
        continue
    valid.append((email, signup, int(score)))

# Step 2: Normalize emails to lowercase
valid = [(e.lower(), s, sc) for e, s, sc in valid]

# Step 3: Normalize dates
def normalize_date(d):
    # Try YYYY-MM-DD
    try:
        dt = datetime.strptime(d, "%Y-%m-%d")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass
    # Try DD/MM/YYYY
    try:
        dt = datetime.strptime(d, "%d/%m/%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        pass
    return d

valid = [(e, normalize_date(s), sc) for e, s, sc in valid]

# Step 4: Deduplicate by email, keep highest score
best = {}
for e, s, sc in valid:
    if e not in best or sc > best[e][1]:
        best[e] = (s, sc)

# Step 5: Sort by email ascending
result = []
for e in sorted(best.keys()):
    result.append({"email": e, "signup": best[e][0], "score": best[e][1]})

with open("output.json", "w") as f:
    json.dump(result, f, indent=2)

print("Done. Output:")
print(json.dumps(result, indent=2))
