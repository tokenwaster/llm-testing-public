import csv
import json
from datetime import datetime

rows = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get("email") or "").strip()
        signup = (row.get("signup") or "").strip()
        score = (row.get("score") or "").strip()
        if "@" not in email or email == "" or score == "":
            continue
        email = email.lower()
        if "/" in signup:
            signup = datetime.strptime(signup, "%d/%m/%Y").strftime("%Y-%m-%d")
        else:
            signup = datetime.strptime(signup, "%Y-%m-%d").strftime("%Y-%m-%d")
        score = int(score)
        rows.append({"email": email, "signup": signup, "score": score})

best = {}
for row in rows:
    prev = best.get(row["email"])
    if prev is None or row["score"] > prev["score"]:
        best[row["email"]] = row

result = [best[e] for e in sorted(best)]
with open("output.json", "w") as f:
    json.dump(result, f, indent=2)
    f.write("\n")

print(json.dumps(result, indent=2))
