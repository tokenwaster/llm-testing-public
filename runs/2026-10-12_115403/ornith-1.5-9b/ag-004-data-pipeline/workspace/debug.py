import csv
import json
import re

INPUT = "data.csv"
OUTPUT = "output.json"


def normalize_date(value):
    value = value.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", value)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", value)
    if m:
        day, month, year = m.group(1), m.group(2), m.group(3)
        return f"{year}-{month}-{day}"
    raise ValueError(f"Unrecognized date format: {value!r}")


def main():
    rows = []
    with open(INPUT, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        for parts in reader:
            print("ROW:", parts)
            if len(parts) < 3:
                continue
            email_raw, signup_raw, score_raw = parts[0], parts[1], parts[2]
            email = email_raw.strip()
            signup = signup_raw.strip()
            score = score_raw.strip()
            if "@" not in email:
                print("  -> drop no @")
                continue
            if email == "":
                print("  -> drop empty email")
                continue
            if score == "":
                print("  -> drop empty score")
                continue
            email = email.lower()
            signup = normalize_date(signup)
            print("  -> keep", email, signup, int(score))

    print("=== best ===")
    best = {}
    for e, s, sc in rows:
        best[e] = (int(sc), e, s)
    print(best)


if __name__ == "__main__":
    main()
