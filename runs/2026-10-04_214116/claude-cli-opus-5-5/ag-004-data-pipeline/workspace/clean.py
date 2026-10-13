import csv
import json
import re

best = {}
with open("data.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        email = (row.get("email") or "").strip()
        score = (row.get("score") or "").strip()
        signup = (row.get("signup") or "").strip()
        if not email or "@" not in email or not score:
            continue
        email = email.lower()
        m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", signup)
        if m:
            signup = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
        rec = {"email": email, "signup": signup, "score": int(score)}
        if email not in best or rec["score"] > best[email]["score"]:
            best[email] = rec

out = [best[e] for e in sorted(best)]
with open("output.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
