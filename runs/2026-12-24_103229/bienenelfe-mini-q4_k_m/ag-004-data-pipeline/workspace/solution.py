import csv
import json
import re


def parse_signup(signup: str) -> str:
    signup = signup.strip()
    # Already YYYY-MM-DD
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", signup):
        return signup
    # DD/MM/YYYY -> YYYY-MM-DD
    parts = signup.split("/")
    if len(parts) == 3:
        day, month, year = parts
        # Ensure valid numeric values / format
        return f"{int(year)}-{int(month):02d}-{int(day):02d}"
    return signup


def main() -> None:
    best = {}
    with open("data.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = row["email"].strip().lower()
            signup = row["signup"].strip()
            score_str = row["score"].strip()

            # Drop invalid rows
            if not email or "@" not in email or not score_str:
                continue
            try:
                score = int(score_str)
            except ValueError:
                continue

            normalized_email = email
            signup_norm = parse_signup(signup)
            record = {
                "email": normalized_email,
                "signup": signup_norm,
                "score": score,
            }

            # Keep highest score for duplicate email
            if normalized_email not in best or record["score"] > best[normalized_email]["score"]:
                best[normalized_email] = record

    records = [best[email] for email in sorted(best.keys())]
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)


if __name__ == "__main__":
    main()
