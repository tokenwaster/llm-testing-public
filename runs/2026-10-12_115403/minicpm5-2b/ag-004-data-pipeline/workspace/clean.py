import csv
import json
from collections import defaultdict

def main():
    rows = []
    with open("data.csv", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            email = r["email"].strip()
            signup = r["signup"].strip()
            score_raw = r["score"].strip()

            # Rule 1: drop invalid rows (no @, empty email, or empty score)
            if "@" not in email or not email or not score_raw:
                print(f"DROP by rule 1: {email!r}, {signup!r}, {score_raw!r}")
                continue

            # Rule 2: normalize emails to lowercase
            email = email.lower()

            # Rule 3: normalize dates
            if "/" in signup:
                day, month, year = signup.split("/")
                signup = f"{year}-{month}-{day}"
            else:
                import re
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", signup):
                    print(f"DROP invalid date: {signup!r}")
                    continue

            score = int(float(score_raw))

            rows.append({"email": email, "signup": signup, "score": score})

    # Rule 4: deduplicate by email, keep highest score (scores unique per email)
    best = {}
    for r in rows:
        e = r["email"]
        if e not in best or r["score"] > best[e]["score"]:
            best[e] = r

    print("Best after dedup:", len(best))

    deduped = list(best.values())

    # Rule 5: sort by email ascending
    deduped.sort(key=lambda x: x["email"])

    with open("output.json", "w") as f:
        json.dump(deduped, f, indent=2)

if __name__ == "__main__":
    main()
