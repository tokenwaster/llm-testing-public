import csv
import json
from datetime import datetime


def normalize_date(date_str: str) -> str:
    date_str = date_str.strip()
    if "/" in date_str:
        dt = datetime.strptime(date_str, "%d/%m/%Y")
        return dt.strftime("%Y-%m-%d")
    # Validate YYYY-MM-DD format
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return dt.strftime("%Y-%m-%d")


def main() -> None:
    best_by_email: dict[str, dict] = {}

    with open("data.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = (row.get("email") or "").strip()
            score_str = (row.get("score") or "").strip()
            signup_str = (row.get("signup") or "").strip()

            # Rule 1: Drop invalid rows
            if not email or "@" not in email or not score_str:
                continue

            # Rule 2: Normalize email to lowercase
            email = email.lower()

            # Rule 3: Normalize date to YYYY-MM-DD
            signup = normalize_date(signup_str)

            score = int(score_str)

            # Rule 4: Deduplicate by email, keeping highest score
            if email not in best_by_email or score > best_by_email[email]["score"]:
                best_by_email[email] = {
                    "email": email,
                    "signup": signup,
                    "score": score,
                }

    # Rule 5: Sort by email ascending
    result = [best_by_email[email] for email in sorted(best_by_email)]

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")

    print(f"Wrote {len(result)} records to output.json")


if __name__ == "__main__":
    main()
