import csv
import json
from datetime import datetime
from pathlib import Path


root = Path(__file__).resolve().parent
best = {}

with (root / "data.csv").open(newline="", encoding="utf-8-sig") as source:
    for row in csv.DictReader(source):
        email = row["email"].strip()
        score_text = row["score"].strip()
        if not email or "@" not in email or not score_text:
            continue

        email = email.lower()
        signup = row["signup"].strip()
        if "/" in signup:
            signup = datetime.strptime(signup, "%d/%m/%Y").strftime("%Y-%m-%d")

        record = {"email": email, "signup": signup, "score": int(score_text)}
        if email not in best or record["score"] > best[email]["score"]:
            best[email] = record

result = [best[email] for email in sorted(best)]
(root / "output.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
