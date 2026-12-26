import csv
import json
from datetime import datetime


def normalize_date(value: str) -> str:
    value = value.strip()
    if "/" in value:
        return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")
    return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")


def main() -> None:
    best_by_email = {}

    with open("data.csv", "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = (row.get("email") or "").strip()
            score_str = (row.get("score") or "").strip()
            signup_str = (row.get("signup") or "").strip()

            if not email or "@" not in email or not score_str:
                continue

            email_norm = email.lower()
            signup_norm = normalize_date(signup_str)
            score = int(score_str)

            record = {
                "email": email_norm,
                "signup": signup_norm,
                "score": score,
            }

            existing = best_by_email.get(email_norm)
            if existing is None or score > existing["score"]:
                best_by_email[email_norm] = record

    result = [best_by_email[k] for k in sorted(best_by_email)]

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
