import csv
import json
from datetime import datetime
from pathlib import Path


def normalize_signup(value: str) -> str:
    value = value.strip()
    if "/" in value:
        return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")
    # Validate ISO dates while preserving the required YYYY-MM-DD representation.
    datetime.strptime(value, "%Y-%m-%d")
    return value


records_by_email = {}
with Path("data.csv").open(newline="", encoding="utf-8") as source:
    for row in csv.DictReader(source):
        email = (row.get("email") or "").strip()
        score_text = (row.get("score") or "").strip()
        if not email or "@" not in email or not score_text:
            continue

        email = email.lower()
        record = {
            "email": email,
            "signup": normalize_signup(row["signup"]),
            "score": int(score_text),
        }
        if email not in records_by_email or record["score"] > records_by_email[email]["score"]:
            records_by_email[email] = record

output = [records_by_email[email] for email in sorted(records_by_email)]
Path("output.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
