import csv, json
from datetime import datetime

best = {}
with open("data.csv", newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        email = (r["email"] or "").strip()
        score = (r["score"] or "").strip()
        if "@" not in email or not score:
            continue
        email = email.lower()
        d = r["signup"].strip()
        d = datetime.strptime(d, "%d/%m/%Y" if "/" in d else "%Y-%m-%d").strftime("%Y-%m-%d")
        rec = {"email": email, "signup": d, "score": int(score)}
        if email not in best or rec["score"] > best[email]["score"]:
            best[email] = rec

out = [best[k] for k in sorted(best)]
with open("output.json", "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
