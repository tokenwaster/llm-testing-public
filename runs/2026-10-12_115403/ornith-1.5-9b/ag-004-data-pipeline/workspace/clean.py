import csv
import json
import re

INPUT = "data.csv"
OUTPUT = "output.json"


def normalize_date(value):
    """Return YYYY-MM-DD for both YYYY-MM-DD and DD/MM/YYYY inputs."""
    value = value.strip()
    # YYYY-MM-DD
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", value)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    # DD/MM/YYYY
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", value)
    if m:
        day, month, year = m.group(1), m.group(2), m.group(3)
        return f"{year}-{month}-{day}"
    raise ValueError(f"Unrecognized date format: {value!r}")


def main():
    kept = []
    with open(INPUT, newline="") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for parts in reader:
            if len(parts) < 3:
                continue
            email_raw, signup_raw, score_raw = parts[0], parts[1], parts[2]

            email = email_raw.strip()
            signup = signup_raw.strip()
            score = score_raw.strip()

            # Rule 1: drop invalid rows
            if "@" not in email:
                continue
            if email == "":
                continue
            if score == "":
                continue

            # Rule 2: normalize email to lowercase
            email = email.lower()

            # Rule 3: normalize date
            signup = normalize_date(signup)

            kept.append((email, signup, int(score)))

    # Rule 4: deduplicate by email, keep highest score (no ties)
    best = {}
    for email, signup, score in kept:
        if email not in best or score > best[email][0]:
            best[email] = (score, email, signup)

    # Build final list
    records = [
        {"email": e, "signup": s, "score": sc}
        for e, (sc, e, s) in best.items()
    ]

    # Rule 5: sort by email ascending
    records.sort(key=lambda r: r["email"])

    with open(OUTPUT, "w") as f:
        json.dump(records, f, indent=2)

    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
