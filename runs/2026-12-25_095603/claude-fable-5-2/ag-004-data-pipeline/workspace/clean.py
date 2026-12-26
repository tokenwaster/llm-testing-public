import csv
import json
import re

best = {}
with open("data.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        email = (row.get("email") or "").strip()
        signup = (row.get("signup") or "").strip()
        score = (row.get("score") or "").strip()

        # 1. drop invalid rows
        if not email or "@" not in email or not score:
            continue

        # 2. normalize email
        email = email.lower()

        # 3. normalize date
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", signup)
        if m:
            d, mth, y = m.groups()
            signup = f"{y}-{int(mth):02d}-{int(d):02d}"
        elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", signup):
            raise ValueError(f"Unexpected date format: {signup!r}")

        rec = {"email": email, "signup": signup, "score": int(score)}

        # 4. dedupe, keep highest score
        if email not in best or rec["score"] > best[email]["score"]:
            best[email] = rec

# 5. sort by email
out = sorted(best.values(), key=lambda r: r["email"])

with open("output.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

print(json.dumps(out, indent=2))
