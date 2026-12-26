import csv
import json
import re
from collections import defaultdict


def normalize_date(value):
    """Return YYYY-MM-DD, or None if not a valid date."""
    value = value.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return value
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", value)
    if m:
        dd, mm, yyyy = m.groups()
        return f"{yyyy}-{mm}-{dd}"
    return None


def main():
    rows = []
    with open("data.csv", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            email = (raw.get("email") or "").strip()
            signup = (raw.get("signup") or "").strip()
            score = (raw.get("score") or "").strip()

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
            if signup is None:
                continue

            # Rule 4: parse score as integer
            try:
                score_int = int(score)
            except ValueError:
                continue

            rows.append({"email": email, "signup": signup, "score": score_int})

    # Rule 4: deduplicate by email, keep highest score
    best = {}
    for row in rows:
        cur = best.get(row["email"])
        if cur is None or row["score"] > cur["score"]:
            best[row["email"]] = row

    # Rule 5: sort by email ascending
    result = sorted(best.values(), key=lambda r: r["email"])

    with open("output.json", "w") as f:
        json.dump(result, f, indent=2)
        f.write("\n")

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
