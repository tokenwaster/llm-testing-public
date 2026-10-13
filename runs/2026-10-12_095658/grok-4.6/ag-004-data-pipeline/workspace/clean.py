import csv
import json
from datetime import datetime

rows = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get("email") or "").strip()
        signup = (row.get("signup") or "").strip()
        score_raw = (row.get("score") or "").strip()
        if not email or "@" not in email or not score_raw:
            continue
        email = email.lower()
        if "/" in signup:
            signup = datetime.strptime(signup, "%d/%m/%Y").strftime("%Y-%m-%d")
        else:
            # validate YYYY-MM-DD
            datetime.strptime(signup, "%Y-%m-%d")
        score = int(score_raw)
        rows.append({"email": email, "signup": signup, "score": score})

best = {}
for r in rows:
    prev = best.get(r["email"])
    if prev is None or r["score"] > prev["score"]:
        best[r["email"]] = r

out = [best[k] for k in sorted(best.keys())]
with open("output.json", "w") as f:
    json.dump(out, f, indent=2)
    f.write("\n")

print(json.dumps(out, indent=2))
