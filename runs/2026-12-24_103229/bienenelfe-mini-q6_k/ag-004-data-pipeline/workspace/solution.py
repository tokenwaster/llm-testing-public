import csv
import json
from datetime import datetime


def normalize_date(date_str):
    date_str = date_str.strip()
    if "-" in date_str:
        # already YYYY-MM-DD
        return date_str
    # DD/MM/YYYY -> YYYY-MM-DD
    return datetime.strptime(date_str, "%d/%m/%Y").strftime("%Y-%m-%d")


def main():
    records = []
    with open("data.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = (row["email"] or "").strip()
            signup = (row["signup"] or "").strip()
            score_str = (row["score"] or "").strip()

            # Invalid rows
            if not email or "@" not in email:
                continue
            if score_str == "":
                continue

            email_norm = email.lower()
            signup_norm = normalize_date(signup)
            score = int(score_str)

            records.append({
                "email": email_norm,
                "signup": signup_norm,
                "score": score,
            })

    # Deduplicate by email, keep highest score
    best = {}
    for rec in records:
        em = rec["email"]
        if em not in best or rec["score"] > best[em]["score"]:
            best[em] = rec

    result = list(best.values())
    result.sort(key=lambda r: r["email"])

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
