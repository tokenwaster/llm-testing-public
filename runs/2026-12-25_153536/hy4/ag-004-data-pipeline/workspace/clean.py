import csv
import json
from datetime import datetime


def normalize_date(value):
    value = value.strip()
    if "-" in value:
        dt = datetime.strptime(value, "%Y-%m-%d")
    else:
        dt = datetime.strptime(value, "%d/%m/%Y")
    return dt.strftime("%Y-%m-%d")


def main():
    with open("data.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    records = []
    for row in rows:
        email = (row.get("email") or "").strip()
        score_raw = (row.get("score") or "").strip()
        signup = (row.get("signup") or "").strip()

        # 1. Drop invalid rows
        if not email or "@" not in email or not score_raw:
            continue

        # 2. Normalize email
        email = email.lower()

        # 3. Normalize date
        signup = normalize_date(signup)

        records.append({
            "email": email,
            "signup": signup,
            "score": int(score_raw),
        })

    # 4. Deduplicate by email, keeping highest score
    best = {}
    for rec in records:
        if rec["email"] not in best or rec["score"] > best[rec["email"]]["score"]:
            best[rec["email"]] = rec

    # 5. Sort by email ascending
    result = sorted(best.values(), key=lambda r: r["email"])

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
