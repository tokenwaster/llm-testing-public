import csv, json
from datetime import datetime

best = {}
with open("data.csv", newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        email = (r["email"] or "").strip().lower()
        score = (r["score"] or "").strip()
        if "@" not in email or not score:
            continue
        d = r["signup"].strip()
        fmt = "%d/%m/%Y" if "/" in d else "%Y-%m-%d"
        rec = {"email": email,
               "signup": datetime.strptime(d, fmt).strftime("%Y-%m-%d"),
               "score": int(score)}
        if email not in best or rec["score"] > best[email]["score"]:
            best[email] = rec
with open("output.json", "w") as f:
    json.dump([best[k] for k in sorted(best)], f, indent=2)
print(open("output.json").read())
