import csv
import json

rows = []
with open("data.csv", newline="") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

valid = []
for r in rows:
    email = (r.get("email") or "").strip()
    score = (r.get("score") or "").strip()
    if "@" not in email or email == "" or score == "":
        continue
    valid.append(r)

def norm_email(e):
    return e.strip().lower()

def norm_date(s):
    s = s.strip()
    if "-" in s:
        return s
    parts = s.split("/")
    if len(parts) == 3:
        d, m, y = parts
        return f"{y}-{m}-{d}"
    raise ValueError(s)

best = {}
for r in valid:
    email = norm_email(r["email"])
    score = int(r["score"].strip())
    signup = norm_date(r["signup"])
    if email not in best or score > best[email]["score"]:
        best[email] = {"email": email, "signup": signup, "score": score}

out = [best[e] for e in sorted(best)]
with open("output.json", "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
