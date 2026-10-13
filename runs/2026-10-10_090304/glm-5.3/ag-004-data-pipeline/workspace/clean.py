import csv
import json

INPUT = "data.csv"
OUTPUT = "output.json"


def is_invalid(row):
    """Rule 1: invalid if email empty, email has no '@', or score is empty."""
    email = row.get("email", "")
    score = row.get("score", "")
    if email is None or email.strip() == "":
        return True
    if "@" not in email:
        return True
    if score is None or str(score).strip() == "":
        return True
    return False


def normalize_email(email):
    """Rule 2: lowercase."""
    return email.strip().lower()


def normalize_date(date_str):
    """Rule 3: keep YYYY-MM-DD as is; convert DD/MM/YYYY to YYYY-MM-DD."""
    date_str = date_str.strip()
    if "/" in date_str:
        day, month, year = date_str.split("/")
        return f"{year}-{int(month):02d}-{int(day):02d}"
    return date_str  # already YYYY-MM-DD


def main():
    rows = []
    with open(INPUT, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if is_invalid(row):
                continue

            email = normalize_email(row["email"])          # rule 2
            signup = normalize_date(row["signup"])          # rule 3
            score = int(str(row["score"]).strip())

            rows.append({"email": email, "signup": signup, "score": score})

    # Rule 4: dedupe by email, keep highest score
    best = {}
    for rec in rows:
        if rec["email"] not in best or rec["score"] > best[rec["email"]]["score"]:
            best[rec["email"]] = rec

    # Rule 5: sort by email ascending
    result = sorted(best.values(), key=lambda r: r["email"])

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")

    print(f"Wrote {len(result)} records to {OUTPUT}:")
    for r in result:
        print(f"  {r}")


if __name__ == "__main__":
    main()
